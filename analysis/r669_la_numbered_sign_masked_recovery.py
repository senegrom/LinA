"""R669 -- FROZEN LINEAR-B MASKED-VALUE PROCEDURE ON LINEAR A.

PREREGISTRATION (recorded before inspecting R669 candidate rankings)
===================================================================

Question and target population
------------------------------
When the successful R668 known-script procedure is transferred without
threshold retuning, does any unvalued numbered Linear A sign yield the same
conventional Linear B syllabic candidate across two committed Linear B
digitizations, independent Linear A physical objects/sites, and a held-out
Linear A form?  The five primary targets fixed before this run are ``*118``,
``*301``, ``*306``, ``*314``, and ``*47``.  The look-elsewhere population is
every numbered sign with at least two clean in-word contexts, two distinct word
forms, and two face-collapsed physical objects.  Primary targets remain in the
inventory even if ineligible or underpowered.

This is a transfer/abstention test.  It is not a cognate search and does not
assume that Linear A is Greek or that shared sign shapes kept Linear B values.

Corpus snapshot and identifier crosswalk
----------------------------------------
The frozen Linear A source is
``data/lineara.xyz/LinearAInscriptions.json``.  Its mapping keys are record
identifiers.  A terminal lowercase face suffix after the final document number
is removed (for example HT9a/b -> HT9 and GO2r/v -> GO2); every result retains
the contributing record ids.  The target lexicons and name-slot annotations
are the four committed Zolden tables used by R668.  R668's script and JSON
report are declared inputs: the report must say ``POSITIVE_CONTROL_PASS``, list
61 candidates, and freeze ``min_support=16`` and ``min_margin=.10``.  SHA-256
hashes for every input are emitted.

Unit of independence
--------------------
The inferential unit is a face-collapsed Linear A physical object.  A context
is a unique ``(target sign, physical object, normalized word form)`` tuple, so
duplicate tokens and opposite faces cannot inflate counts.  Word forms and
objects are joined into connected components before deterministic 70/30
discovery/validation assignment; consequently neither a physical object nor a
word form can leak across partitions.  Site and support strata are descriptive
gates, never extra independent samples.

Primary statistic and directional prediction
--------------------------------------------
For each sign, the primary statistic is the R668 paired normalized score of the
top conventional value across the A and B Linear B digitizations.  The
directional prediction is that the same top candidate appears in both
directions, reaches the frozen R668 support and relative-margin thresholds,
recurs in at least two discovery objects, forms, and sites in *both* target
digitizations, survives leave-one-discovery-object-out refits, and supports a
previously unseen validation form in both digitizations.

Frozen masking and score
------------------------
All occurrences of the target numbered sign in one Linear A word are replaced
by each of R668's 61 candidates.  Other segments must themselves be one of
those clean conventional syllabic candidates.  In each target digitization a
candidate receives R668 support only from a *different* word related by exactly
one terminal insertion, deletion, or substitution.  A masked terminal cannot
be substituted or deleted.  Each context contributes
``1 / number_of_supported_candidates``.  Ranking and bidirectional
normalization/tie-breaking are copied from R668.  Exact reconstructed Linear B
homographs and name-slot membership are reported solely as leakage/onomasticon
diagnostics; they contribute zero primary score.

Held-out partition and stability
--------------------------------
SHA-256 of seed, target, and each object/form connected component determines
the validation components (30%, with at least one discovery component).  Only
discovery contexts rank values.  Validation is successful only for a form and
physical object absent from discovery and only when both digitizations support
the frozen discovery winner.  Where at least two discovery objects exist, the
winner is refit after leaving each object out; every refit must agree for
promotion.

Null, simulations, multiplicity, and look-elsewhere control
-----------------------------------------------------------
For each searched sign, 10,000 paired-label simulations permute digitization
B's candidate labels relative to digitization A while preserving both complete
score vectors.  Candidate-level p-values compare each observed paired score to
its permuted-label score.  A sign-level maximum-score p-value compares the
selected maximum to the maximum after each permutation.  A secondary 10,000
draw uniform-random-value null reports how often a random candidate reaches the
selected score.  Holm adjustment covers every searched sign/candidate pair
(``number_of_searched_signs * 61``); sign-level maxima are also Holm-adjusted
over all searched signs.  Selection is therefore never tested only against the
five named targets.

Damage, uncertainty, ligatures, numerals, and dividers
------------------------------------------------------
Only literal ``transliteratedWords`` items with two or more hyphen-delimited
segments are eligible.  A clean item contains exactly one numbered-sign type
(repetition of that same sign is allowed), and every other segment is an R668
candidate after uppercase/lowercase and Unicode-subscript normalization.  The
whole item is excluded if it contains ``+`` ligature notation, brackets,
quotes, punctuation, damage/uncertainty notation, another numbered sign, a
numeral, logogram, fraction, divider, or non-candidate segment.  Standalone
numbered signs are inventoried but never treated as syllabic word contexts.
Digits inside ``*NN`` and conventional values such as ``a2`` are identifiers,
not numerical evidence.  ``translatedWords`` is never read.

Register and support gates
--------------------------
The R668 thresholds are applied literally and without Linear A tuning:
``min_direction_support >= 16`` and ``relative_margin >= .10``.  In addition,
the selected candidate must be the directional winner in both digitizations;
have common primary support in at least two discovery contexts, forms,
physical objects, and sites; have common support for at least one held-out
form/object; pass complete leave-one-object stability; and pass both Holm
families at .05.  Site and support counts are emitted for the inventory and
selected-candidate evidence.  No special Zakros exception is allowed; Zakros
is reported as a site stratum under the same gates.

Seed, software, and promotion rule
----------------------------------
Seed: 66920260824.  Simulations: 10,000.  Python >=3.10, standard library only;
the exact runtime is emitted.  No threshold, candidate inventory, or gate may
be changed after seeing R669 outcomes.  Passing every gate permits only
``PROVISIONAL_VALUE_CANDIDATE`` at the phonetic feature/value level.  It is not
``READ``, supplies no gloss or language identification, and causes no corpus or
translation mutation.  Failure, weak support, exact-homograph-only evidence,
or instability yields ``ABSTAIN``/``UNDERPOWERED`` without reinterpretation.
"""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import random
import re
import sys
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable


REPO = Path(__file__).resolve().parents[1]
BASELINE = REPO / "data/lineara.xyz/LinearAInscriptions.json"
R668_SCRIPT = REPO / "analysis/r668_lb_masked_value_calibration.py"
R668_REPORT = REPO / "reports/r668/lb_masked_value_calibration.json"
OUT_TEXT = REPO / "analysis/r669_la_numbered_sign_masked_recovery_results.txt"
OUT_JSON = REPO / "reports/r669/numbered_sign_masked_recovery.json"
OUT_TSV = REPO / "reports/r669/numbered_sign_masked_recovery.tsv"

PRIMARY_TARGETS = ("*118", "*301", "*306", "*314", "*47")
SEED = 66920260824
N_SIM = 10_000
VALIDATION_SHARE = 0.30
FROZEN_MIN_SUPPORT = 16
FROZEN_MIN_MARGIN = 0.10
ALPHA = 0.05
NUMBERED_SEGMENT_RE = re.compile(r"^\*[0-9]+[A-Z]*$")
NUMBERED_FIND_RE = re.compile(r"\*[0-9]+[A-Z]*")
FACE_RE = re.compile(r"^(.*\d)[a-z]+$")
SUBSCRIPT_TRANSLATION = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def stable_int(*parts: object) -> int:
    material = "|".join(str(part) for part in (SEED, *parts))
    return int.from_bytes(hashlib.sha256(material.encode("utf-8")).digest(), "big")


def physical_object_id(record_id: str) -> str:
    """Collapse terminal face labels without damaging series names (Wa/Wc)."""

    match = FACE_RE.match(record_id)
    return match.group(1) if match else record_id


def load_r668() -> Any:
    spec = importlib.util.spec_from_file_location("r669_frozen_r668", R668_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot import frozen R668 procedure: {R668_SCRIPT}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@dataclass(frozen=True)
class LAContext:
    context_id: str
    target: str
    physical_object: str
    form: str
    tokens: tuple[str, ...]
    record_ids: tuple[str, ...]
    line_numbers: tuple[int, ...]
    sites: tuple[str, ...]
    supports: tuple[str, ...]


def normalized_candidate_segment(segment: str, candidates: frozenset[str]) -> str | None:
    normalized = segment.translate(SUBSCRIPT_TRANSLATION).lower()
    return normalized if normalized in candidates else None


def normalize_clean_la_word(
    raw: str, candidates: frozenset[str]
) -> tuple[str, tuple[str, ...]] | None:
    """Return the sole numbered target and a clean normalized word, or None."""

    value = raw.translate(SUBSCRIPT_TRANSLATION).strip()
    if "+" in value:
        return None
    pieces = value.split("-")
    if len(pieces) < 2 or any(not piece for piece in pieces):
        return None
    targets: list[str] = []
    normalized: list[str] = []
    for piece in pieces:
        if NUMBERED_SEGMENT_RE.fullmatch(piece):
            targets.append(piece)
            normalized.append(piece)
            continue
        syllable = normalized_candidate_segment(piece, candidates)
        if syllable is None:
            return None
        normalized.append(syllable)
    if not targets or len(set(targets)) != 1:
        return None
    return targets[0], tuple(normalized)


def _counter_dict(values: Iterable[str]) -> dict[str, int]:
    return dict(sorted(Counter(values).items()))


def extract_inventory_and_contexts(
    baseline: dict[str, dict[str, Any]], candidates: frozenset[str]
) -> tuple[list[dict[str, Any]], dict[str, list[LAContext]], dict[str, Any]]:
    raw_occurrences: Counter[str] = Counter()
    raw_word_items: Counter[str] = Counter()
    standalone: Counter[str] = Counter()
    raw_records: dict[str, set[str]] = defaultdict(set)
    raw_objects: dict[str, set[str]] = defaultdict(set)
    raw_sites: dict[str, set[str]] = defaultdict(set)
    raw_supports: dict[str, set[str]] = defaultdict(set)
    exclusions = Counter()
    grouped: dict[tuple[str, str, str], dict[str, Any]] = {}

    for record_id, record in baseline.items():
        object_id = physical_object_id(record_id)
        site = str(record.get("site") or "UNKNOWN").strip() or "UNKNOWN"
        support = str(record.get("support") or "UNKNOWN").strip() or "UNKNOWN"
        line_number = 1
        for item in record.get("transliteratedWords", []):
            if not isinstance(item, str):
                continue
            if item == "\n":
                line_number += 1
                continue
            found = NUMBERED_FIND_RE.findall(item.translate(SUBSCRIPT_TRANSLATION))
            for sign in found:
                raw_occurrences[sign] += 1
                raw_records[sign].add(record_id)
                raw_objects[sign].add(object_id)
                raw_sites[sign].add(site)
                raw_supports[sign].add(support)
            for sign in set(found):
                raw_word_items[sign] += 1
            stripped = item.translate(SUBSCRIPT_TRANSLATION).strip()
            if NUMBERED_SEGMENT_RE.fullmatch(stripped):
                standalone[stripped] += 1
            if not found:
                continue
            if len(stripped.split("-")) < 2:
                exclusions["standalone_or_nonword"] += 1
                continue
            if "+" in stripped:
                exclusions["ligature_notation"] += 1
                continue
            clean = normalize_clean_la_word(item, candidates)
            if clean is None:
                exclusions["unclean_or_multiple_numbered_types"] += 1
                continue
            target, tokens = clean
            form = "-".join(tokens)
            key = (target, object_id, form)
            bucket = grouped.setdefault(
                key,
                {
                    "records": set(),
                    "lines": set(),
                    "sites": set(),
                    "supports": set(),
                    "tokens": tokens,
                },
            )
            bucket["records"].add(record_id)
            bucket["lines"].add(line_number)
            bucket["sites"].add(site)
            bucket["supports"].add(support)

    by_target: dict[str, list[LAContext]] = defaultdict(list)
    for (target, object_id, form), bucket in sorted(grouped.items()):
        digest = hashlib.sha256(
            f"{target}|{object_id}|{form}".encode("utf-8")
        ).hexdigest()[:16]
        by_target[target].append(
            LAContext(
                context_id=f"{target}:{digest}",
                target=target,
                physical_object=object_id,
                form=form,
                tokens=bucket["tokens"],
                record_ids=tuple(sorted(bucket["records"])),
                line_numbers=tuple(sorted(bucket["lines"])),
                sites=tuple(sorted(bucket["sites"])),
                supports=tuple(sorted(bucket["supports"])),
            )
        )

    all_signs = sorted(set(raw_occurrences) | set(PRIMARY_TARGETS))
    inventory: list[dict[str, Any]] = []
    for sign in all_signs:
        contexts = by_target.get(sign, [])
        objects = {context.physical_object for context in contexts}
        forms = {context.form for context in contexts}
        sites = {site for context in contexts for site in context.sites}
        supports = {support for context in contexts for support in context.supports}
        eligible = len(contexts) >= 2 and len(objects) >= 2 and len(forms) >= 2
        inventory.append(
            {
                "sign": sign,
                "primary_target": sign in PRIMARY_TARGETS,
                "raw_segment_occurrences": raw_occurrences[sign],
                "raw_word_items": raw_word_items[sign],
                "raw_records": len(raw_records[sign]),
                "raw_physical_objects": len(raw_objects[sign]),
                "raw_sites": sorted(raw_sites[sign]),
                "raw_supports": sorted(raw_supports[sign]),
                "standalone_occurrences_excluded": standalone[sign],
                "clean_contexts": len(contexts),
                "clean_forms": len(forms),
                "clean_physical_objects": len(objects),
                "clean_sites": sorted(sites),
                "clean_supports": sorted(supports),
                "clean_context_site_counts": _counter_dict(
                    site for context in contexts for site in context.sites
                ),
                "clean_context_support_counts": _counter_dict(
                    support for context in contexts for support in context.supports
                ),
                "eligible": eligible,
                "eligibility_rule": "contexts>=2 and forms>=2 and physical_objects>=2",
            }
        )
    audit = {
        "baseline_records": len(baseline),
        "raw_numbered_sign_types": len(raw_occurrences),
        "clean_context_tuples": sum(len(rows) for rows in by_target.values()),
        "clean_target_types": sum(bool(rows) for rows in by_target.values()),
        "exclusions_by_word_item": dict(sorted(exclusions.items())),
        "translatedWords_read": False,
        "face_collapse_examples": {
            "HT9a": physical_object_id("HT9a"),
            "HT9b": physical_object_id("HT9b"),
            "GO2r": physical_object_id("GO2r"),
            "GO2v": physical_object_id("GO2v"),
            "HTWa1001": physical_object_id("HTWa1001"),
        },
    }
    return inventory, dict(by_target), audit


def connected_context_split(
    target: str, contexts: list[LAContext]
) -> tuple[list[LAContext], list[LAContext], dict[str, Any]]:
    """Split object/form components so neither object nor form can leak."""

    adjacency: dict[str, set[str]] = defaultdict(set)
    node_contexts: dict[str, set[int]] = defaultdict(set)
    for index, context in enumerate(contexts):
        object_node = f"O:{context.physical_object}"
        form_node = f"F:{context.form}"
        adjacency[object_node].add(form_node)
        adjacency[form_node].add(object_node)
        node_contexts[object_node].add(index)
        node_contexts[form_node].add(index)

    seen: set[str] = set()
    components: list[tuple[str, set[int]]] = []
    for start in sorted(adjacency):
        if start in seen:
            continue
        queue = deque([start])
        seen.add(start)
        nodes: set[str] = set()
        indices: set[int] = set()
        while queue:
            node = queue.popleft()
            nodes.add(node)
            indices.update(node_contexts[node])
            for neighbor in adjacency[node]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    queue.append(neighbor)
        key = "|".join(sorted(nodes))
        components.append((key, indices))

    ordered = sorted(
        components,
        key=lambda item: (stable_int("component", target, item[0]), item[0]),
    )
    if len(ordered) <= 1:
        validation_components: set[str] = set()
    else:
        n_validation = max(1, round(VALIDATION_SHARE * len(ordered)))
        n_validation = min(n_validation, len(ordered) - 1)
        validation_components = {key for key, _ in ordered[:n_validation]}
    validation_indices = {
        index
        for key, indices in ordered
        if key in validation_components
        for index in indices
    }
    discovery = [row for index, row in enumerate(contexts) if index not in validation_indices]
    validation = [row for index, row in enumerate(contexts) if index in validation_indices]

    discovery_objects = {row.physical_object for row in discovery}
    validation_objects = {row.physical_object for row in validation}
    discovery_forms = {row.form for row in discovery}
    validation_forms = {row.form for row in validation}
    if discovery_objects & validation_objects:
        raise AssertionError(f"{target}: physical-object split leakage")
    if discovery_forms & validation_forms:
        raise AssertionError(f"{target}: form split leakage")
    return discovery, validation, {
        "components": len(ordered),
        "validation_components": len(validation_components),
        "discovery_contexts": len(discovery),
        "validation_contexts": len(validation),
        "discovery_objects": len(discovery_objects),
        "validation_objects": len(validation_objects),
        "discovery_forms": len(discovery_forms),
        "validation_forms": len(validation_forms),
        "object_overlap": 0,
        "form_overlap": 0,
    }


def replace_target(
    tokens: tuple[str, ...], target: str, candidate: str
) -> tuple[tuple[str, ...], frozenset[int]]:
    masked = frozenset(index for index, token in enumerate(tokens) if token == target)
    if not masked:
        raise AssertionError(f"target {target} absent from {tokens}")
    return (
        tuple(candidate if index in masked else token for index, token in enumerate(tokens)),
        masked,
    )


def score_direction(
    r668: Any,
    contexts: list[LAContext],
    target: str,
    candidates: tuple[str, ...],
    digitization: Any,
) -> dict[str, Any]:
    index = r668.build_morph_index(digitization.clean.values())
    scores = Counter({candidate: 0.0 for candidate in candidates})
    support_counts = Counter({candidate: 0 for candidate in candidates})
    support_ids: dict[str, set[str]] = defaultdict(set)
    relative_types: dict[str, set[tuple[str, ...]]] = defaultdict(set)
    exact_counts = Counter({candidate: 0 for candidate in candidates})
    exact_name_counts = Counter({candidate: 0 for candidate in candidates})
    exact_words: dict[str, set[str]] = defaultdict(set)

    for context in contexts:
        supported: dict[str, set[tuple[str, ...]]] = {}
        for candidate in candidates:
            reconstructed, masked = replace_target(context.tokens, target, candidate)
            relatives = r668.supporting_relatives(
                reconstructed, masked, context.tokens, index
            )
            if relatives:
                supported[candidate] = relatives
            word = "-".join(reconstructed)
            if word in digitization.rows:
                exact_counts[candidate] += 1
                exact_words[candidate].add(word)
                exact_name_counts[candidate] += int(word in digitization.names)
        if supported:
            contribution = 1.0 / len(supported)
            for candidate, relatives in supported.items():
                scores[candidate] += contribution
                support_counts[candidate] += 1
                support_ids[candidate].add(context.context_id)
                relative_types[candidate].update(relatives)

    ranking = sorted(
        candidates,
        key=lambda candidate: (-scores[candidate], -support_counts[candidate], candidate),
    )
    exact_ranking = sorted(
        candidates, key=lambda candidate: (-exact_counts[candidate], candidate)
    )
    top = ranking[0]
    exact_top = exact_ranking[0]
    return {
        "label": digitization.label,
        "scores": dict(scores),
        "support_counts": dict(support_counts),
        "support_ids": support_ids,
        "relative_types": relative_types,
        "ranking": ranking,
        "top_candidate": top,
        "top_score": scores[top],
        "top_support_contexts": support_counts[top],
        "exact_counts": dict(exact_counts),
        "exact_name_counts": dict(exact_name_counts),
        "exact_words": exact_words,
        "exact_top_candidate": exact_top,
        "exact_top_count": exact_counts[exact_top],
    }


def combine_directions(
    candidates: tuple[str, ...], directions: list[dict[str, Any]]
) -> dict[str, Any]:
    combined: dict[str, float] = {}
    total_support: dict[str, int] = {}
    for candidate in candidates:
        normalized: list[float] = []
        support = 0
        for direction in directions:
            maximum = max(direction["scores"].values())
            normalized.append(
                direction["scores"][candidate] / maximum if maximum else 0.0
            )
            support += direction["support_counts"][candidate]
        combined[candidate] = sum(normalized) / len(normalized)
        total_support[candidate] = support
    ranking = sorted(
        candidates,
        key=lambda candidate: (-combined[candidate], -total_support[candidate], candidate),
    )
    top, second = ranking[:2]
    margin = (
        (combined[top] - combined[second]) / combined[top]
        if combined[top]
        else 0.0
    )
    return {
        "scores": combined,
        "total_support": total_support,
        "ranking": ranking,
        "top_candidate": top,
        "top_score": combined[top],
        "second_candidate": second,
        "second_score": combined[second],
        "relative_margin": margin,
        # This is intentionally R668's literal threshold statistic: each
        # direction's own winner, even if directional winners differ.
        "frozen_min_direction_support": min(
            direction["top_support_contexts"] for direction in directions
        ),
        "directional_top_agreement": all(
            direction["top_candidate"] == top for direction in directions
        ),
    }


def context_strata(
    context_ids: set[str], context_lookup: dict[str, LAContext]
) -> dict[str, Any]:
    rows = [context_lookup[context_id] for context_id in sorted(context_ids)]
    return {
        "contexts": len(rows),
        "forms": len({row.form for row in rows}),
        "physical_objects": len({row.physical_object for row in rows}),
        "sites": len({site for row in rows for site in row.sites}),
        "supports": len({support for row in rows for support in row.supports}),
        "site_counts": _counter_dict(site for row in rows for site in row.sites),
        "support_counts": _counter_dict(
            support for row in rows for support in row.supports
        ),
        "context_ids": [row.context_id for row in rows],
        "word_forms": sorted({row.form for row in rows}),
        "object_ids": sorted({row.physical_object for row in rows}),
    }


def candidate_support_ids(
    r668: Any,
    contexts: list[LAContext],
    target: str,
    candidate: str,
    digitization: Any,
) -> set[str]:
    index = r668.build_morph_index(digitization.clean.values())
    supported: set[str] = set()
    for context in contexts:
        reconstructed, masked = replace_target(context.tokens, target, candidate)
        if r668.supporting_relatives(reconstructed, masked, context.tokens, index):
            supported.add(context.context_id)
    return supported


def label_null(
    target: str,
    candidates: tuple[str, ...],
    direction_a: dict[str, Any],
    direction_b: dict[str, Any],
    combined: dict[str, Any],
) -> dict[str, Any]:
    max_a = max(direction_a["scores"].values())
    max_b = max(direction_b["scores"].values())
    scores_a = [
        direction_a["scores"][candidate] / max_a if max_a else 0.0
        for candidate in candidates
    ]
    scores_b = [
        direction_b["scores"][candidate] / max_b if max_b else 0.0
        for candidate in candidates
    ]
    observed = [combined["scores"][candidate] for candidate in candidates]
    exceed_candidate = [0] * len(candidates)
    exceed_max = 0
    random_exceed = 0
    random_score_total = 0.0
    null_max_total = 0.0
    rng = random.Random(stable_int("label-null", target))
    indexes = list(range(len(candidates)))
    observed_max = max(observed)
    for _ in range(N_SIM):
        permutation = indexes.copy()
        rng.shuffle(permutation)
        null_scores = [
            (scores_a[index] + scores_b[permutation[index]]) / 2.0
            for index in indexes
        ]
        for index, null_score in enumerate(null_scores):
            exceed_candidate[index] += int(null_score >= observed[index] - 1e-15)
        null_max = max(null_scores)
        null_max_total += null_max
        exceed_max += int(null_max >= observed_max - 1e-15)
        random_score = observed[rng.randrange(len(observed))]
        random_score_total += random_score
        random_exceed += int(random_score >= observed_max - 1e-15)
    return {
        "candidate_raw_p": {
            candidate: (1 + exceed_candidate[index]) / (N_SIM + 1)
            for index, candidate in enumerate(candidates)
        },
        "sign_max_raw_p": (1 + exceed_max) / (N_SIM + 1),
        "mean_permuted_max_score": null_max_total / N_SIM,
        "uniform_random_value": {
            "mean_score": random_score_total / N_SIM,
            "p_score_ge_selected": (1 + random_exceed) / (N_SIM + 1),
        },
    }


def public_direction(
    direction: dict[str, Any], candidates: tuple[str, ...]
) -> dict[str, Any]:
    top_five = direction["ranking"][:5]
    return {
        "digitization": direction["label"],
        "top_candidate": direction["top_candidate"],
        "top_score": direction["top_score"],
        "top_support_contexts": direction["top_support_contexts"],
        "top_five": [
            {
                "candidate": candidate,
                "score": direction["scores"][candidate],
                "support_contexts": direction["support_counts"][candidate],
                "relative_types": len(direction["relative_types"][candidate]),
                "exact_homographs_diagnostic": direction["exact_counts"][candidate],
                "exact_name_slots_diagnostic": direction["exact_name_counts"][candidate],
            }
            for candidate in top_five
        ],
        "exact_homograph_diagnostic": {
            "top_candidate": direction["exact_top_candidate"],
            "top_count": direction["exact_top_count"],
            "excluded_from_primary_score": True,
        },
        "candidate_count": len(candidates),
    }


def analyze_target(
    r668: Any,
    target: str,
    contexts: list[LAContext],
    candidates: tuple[str, ...],
    digitizations: tuple[Any, Any],
    eligible: bool,
) -> dict[str, Any]:
    discovery, validation, split_audit = connected_context_split(target, contexts)
    directions = [
        score_direction(r668, discovery, target, candidates, digitization)
        for digitization in digitizations
    ]
    combined = combine_directions(candidates, directions)
    top = combined["top_candidate"]
    lookup = {context.context_id: context for context in contexts}
    discovery_common = set(directions[0]["support_ids"][top]) & set(
        directions[1]["support_ids"][top]
    )
    validation_by_direction = [
        candidate_support_ids(r668, validation, target, top, digitization)
        for digitization in digitizations
    ]
    validation_common = validation_by_direction[0] & validation_by_direction[1]

    discovery_objects = sorted({context.physical_object for context in discovery})
    loo_predictions: list[dict[str, Any]] = []
    if len(discovery_objects) >= 2:
        for omitted in discovery_objects:
            reduced = [
                context
                for context in discovery
                if context.physical_object != omitted
            ]
            if not reduced:
                continue
            reduced_directions = [
                score_direction(r668, reduced, target, candidates, digitization)
                for digitization in digitizations
            ]
            reduced_combined = combine_directions(candidates, reduced_directions)
            loo_predictions.append(
                {
                    "omitted_object": omitted,
                    "top_candidate": reduced_combined["top_candidate"],
                    "agrees": reduced_combined["top_candidate"] == top,
                }
            )
    loo_agree = sum(row["agrees"] for row in loo_predictions)

    null = label_null(target, candidates, directions[0], directions[1], combined)
    candidate_results = []
    for rank, candidate in enumerate(combined["ranking"], start=1):
        candidate_results.append(
            {
                "candidate": candidate,
                "rank": rank,
                "paired_score": combined["scores"][candidate],
                "total_support": combined["total_support"][candidate],
                "A_score": directions[0]["scores"][candidate],
                "B_score": directions[1]["scores"][candidate],
                "A_support_contexts": directions[0]["support_counts"][candidate],
                "B_support_contexts": directions[1]["support_counts"][candidate],
                "A_exact_homographs_diagnostic": directions[0]["exact_counts"][candidate],
                "B_exact_homographs_diagnostic": directions[1]["exact_counts"][candidate],
                "candidate_raw_p": null["candidate_raw_p"][candidate],
                "candidate_holm_p": None,
            }
        )

    threshold_pass = (
        combined["frozen_min_direction_support"] >= FROZEN_MIN_SUPPORT
        and combined["relative_margin"] >= FROZEN_MIN_MARGIN
    )
    return {
        "sign": target,
        "primary_target": target in PRIMARY_TARGETS,
        "eligible": eligible,
        "contexts": len(contexts),
        "forms": len({context.form for context in contexts}),
        "physical_objects": len({context.physical_object for context in contexts}),
        "sites": sorted({site for context in contexts for site in context.sites}),
        "supports": sorted(
            {support for context in contexts for support in context.supports}
        ),
        "split": split_audit,
        "top_candidate": top,
        "top_score": combined["top_score"],
        "second_candidate": combined["second_candidate"],
        "second_score": combined["second_score"],
        "relative_margin": combined["relative_margin"],
        "frozen_min_direction_support": combined["frozen_min_direction_support"],
        "frozen_threshold_pass": threshold_pass,
        "directional_top_agreement": combined["directional_top_agreement"],
        "directions": [public_direction(direction, candidates) for direction in directions],
        "discovery_common_support": context_strata(discovery_common, lookup),
        "validation_common_support": context_strata(validation_common, lookup),
        "validation_support_by_direction": {
            digitizations[0].label: len(validation_by_direction[0]),
            digitizations[1].label: len(validation_by_direction[1]),
        },
        "leave_one_object_out": {
            "tests": len(loo_predictions),
            "agreements": loo_agree,
            "agreement_rate": loo_agree / len(loo_predictions)
            if loo_predictions
            else None,
            "predictions": loo_predictions,
        },
        "nulls": {
            "simulations": N_SIM,
            "paired_value_label_permutation": {
                "sign_max_raw_p": null["sign_max_raw_p"],
                "sign_max_holm_p": None,
                "mean_permuted_max_score": null["mean_permuted_max_score"],
            },
            "uniform_random_value": null["uniform_random_value"],
        },
        "candidate_results": candidate_results,
        "decision": None,
        "claim_level": "OPAQUE_VALUE_ABSTAIN",
        "corpus_mutation": False,
    }


def holm_adjust(p_values: list[float]) -> list[float]:
    if not p_values:
        return []
    order = sorted(range(len(p_values)), key=p_values.__getitem__)
    adjusted = [1.0] * len(p_values)
    running = 0.0
    total = len(p_values)
    for position, index in enumerate(order):
        running = max(running, min(1.0, p_values[index] * (total - position)))
        adjusted[index] = running
    return adjusted


def apply_multiplicity_and_decisions(records: list[dict[str, Any]]) -> dict[str, Any]:
    candidate_slots = [
        (record, candidate)
        for record in records
        for candidate in record["candidate_results"]
    ]
    adjusted_candidates = holm_adjust(
        [candidate["candidate_raw_p"] for _, candidate in candidate_slots]
    )
    for (_, candidate), adjusted in zip(candidate_slots, adjusted_candidates):
        candidate["candidate_holm_p"] = adjusted

    adjusted_signs = holm_adjust(
        [
            record["nulls"]["paired_value_label_permutation"]["sign_max_raw_p"]
            for record in records
        ]
    )
    for record, adjusted in zip(records, adjusted_signs):
        record["nulls"]["paired_value_label_permutation"]["sign_max_holm_p"] = adjusted
        selected = next(
            candidate
            for candidate in record["candidate_results"]
            if candidate["candidate"] == record["top_candidate"]
        )
        discovery = record["discovery_common_support"]
        validation = record["validation_common_support"]
        loo = record["leave_one_object_out"]
        strict_gates = {
            "population_eligible": record["eligible"],
            "frozen_threshold": record["frozen_threshold_pass"],
            "directional_top_agreement": record["directional_top_agreement"],
            "two_discovery_contexts": discovery["contexts"] >= 2,
            "two_discovery_forms": discovery["forms"] >= 2,
            "two_discovery_objects": discovery["physical_objects"] >= 2,
            "two_discovery_sites": discovery["sites"] >= 2,
            "heldout_form_and_object_both_directions": (
                validation["contexts"] >= 1
                and validation["forms"] >= 1
                and validation["physical_objects"] >= 1
            ),
            "leave_one_object_stability": (
                loo["tests"] >= 2 and loo["agreements"] == loo["tests"]
            ),
            "candidate_family_holm": selected["candidate_holm_p"] <= ALPHA,
            "sign_max_family_holm": adjusted <= ALPHA,
        }
        record["promotion_gates"] = strict_gates
        if all(strict_gates.values()):
            decision = "PROVISIONAL_VALUE_CANDIDATE"
            record["claim_level"] = "PROVISIONAL_PHONETIC_FEATURE_OR_VALUE_CANDIDATE"
        elif not record["eligible"]:
            decision = "INELIGIBLE_ABSTAIN"
        elif record["frozen_min_direction_support"] < FROZEN_MIN_SUPPORT:
            decision = "UNDERPOWERED_FROZEN_SUPPORT_ABSTAIN"
        elif record["relative_margin"] < FROZEN_MIN_MARGIN:
            decision = "LOW_MARGIN_ABSTAIN"
        elif not record["directional_top_agreement"]:
            decision = "DIRECTIONAL_DISAGREEMENT_ABSTAIN"
        elif not strict_gates["heldout_form_and_object_both_directions"]:
            decision = "NO_HELDOUT_FORM_SUPPORT_ABSTAIN"
        elif not strict_gates["leave_one_object_stability"]:
            decision = "OBJECT_INSTABILITY_ABSTAIN"
        elif not (
            strict_gates["candidate_family_holm"]
            and strict_gates["sign_max_family_holm"]
        ):
            decision = "LOOK_ELSEWHERE_ABSTAIN"
        else:
            decision = "INDEPENDENCE_OR_REGISTER_GATE_ABSTAIN"
        record["decision"] = decision

    return {
        "searched_signs": len(records),
        "candidates_per_sign": len(records[0]["candidate_results"]) if records else 0,
        "candidate_tests": len(candidate_slots),
        "candidate_control": "Holm across every searched sign x every R668 candidate",
        "sign_max_tests": len(records),
        "sign_max_control": "Holm across every searched sign maximum",
        "alpha": ALPHA,
        "minimum_candidate_holm_p": min(adjusted_candidates, default=1.0),
        "minimum_sign_max_holm_p": min(adjusted_signs, default=1.0),
    }


def write_tsv(
    inventory: list[dict[str, Any]], records: list[dict[str, Any]]
) -> None:
    OUT_TSV.parent.mkdir(parents=True, exist_ok=True)
    by_sign = {record["sign"]: record for record in records}
    columns = [
        "sign",
        "primary_target",
        "eligible",
        "raw_segment_occurrences",
        "standalone_excluded",
        "clean_contexts",
        "clean_forms",
        "clean_physical_objects",
        "clean_sites",
        "top_candidate",
        "A_top_candidate",
        "B_top_candidate",
        "frozen_min_direction_support",
        "relative_margin",
        "frozen_threshold_pass",
        "discovery_common_objects",
        "discovery_common_sites",
        "validation_common_contexts",
        "loo_agreement_rate",
        "candidate_raw_p",
        "candidate_holm_p",
        "sign_max_raw_p",
        "sign_max_holm_p",
        "exact_A_diagnostic",
        "exact_B_diagnostic",
        "decision",
        "claim_ceiling",
    ]
    with OUT_TSV.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, delimiter="\t")
        writer.writeheader()
        for item in inventory:
            record = by_sign.get(item["sign"])
            row: dict[str, Any] = {
                "sign": item["sign"],
                "primary_target": int(item["primary_target"]),
                "eligible": int(item["eligible"]),
                "raw_segment_occurrences": item["raw_segment_occurrences"],
                "standalone_excluded": item["standalone_occurrences_excluded"],
                "clean_contexts": item["clean_contexts"],
                "clean_forms": item["clean_forms"],
                "clean_physical_objects": item["clean_physical_objects"],
                "clean_sites": ";".join(item["clean_sites"]),
                "claim_ceiling": "PROVISIONAL_PHONETIC_FEATURE_OR_VALUE_ONLY",
            }
            if record is None:
                row.update(
                    {
                        "decision": "NOT_SEARCHED_INELIGIBLE"
                        if not item["primary_target"]
                        else "PRIMARY_NO_CLEAN_CONTEXT",
                    }
                )
            else:
                selected = next(
                    candidate
                    for candidate in record["candidate_results"]
                    if candidate["candidate"] == record["top_candidate"]
                )
                directions = record["directions"]
                row.update(
                    {
                        "top_candidate": record["top_candidate"],
                        "A_top_candidate": directions[0]["top_candidate"],
                        "B_top_candidate": directions[1]["top_candidate"],
                        "frozen_min_direction_support": record[
                            "frozen_min_direction_support"
                        ],
                        "relative_margin": f'{record["relative_margin"]:.6f}',
                        "frozen_threshold_pass": int(
                            record["frozen_threshold_pass"]
                        ),
                        "discovery_common_objects": record[
                            "discovery_common_support"
                        ]["physical_objects"],
                        "discovery_common_sites": record[
                            "discovery_common_support"
                        ]["sites"],
                        "validation_common_contexts": record[
                            "validation_common_support"
                        ]["contexts"],
                        "loo_agreement_rate": (
                            ""
                            if record["leave_one_object_out"]["agreement_rate"] is None
                            else f'{record["leave_one_object_out"]["agreement_rate"]:.6f}'
                        ),
                        "candidate_raw_p": f'{selected["candidate_raw_p"]:.6f}',
                        "candidate_holm_p": f'{selected["candidate_holm_p"]:.6f}',
                        "sign_max_raw_p": f'{record["nulls"]["paired_value_label_permutation"]["sign_max_raw_p"]:.6f}',
                        "sign_max_holm_p": f'{record["nulls"]["paired_value_label_permutation"]["sign_max_holm_p"]:.6f}',
                        "exact_A_diagnostic": selected[
                            "A_exact_homographs_diagnostic"
                        ],
                        "exact_B_diagnostic": selected[
                            "B_exact_homographs_diagnostic"
                        ],
                        "decision": record["decision"],
                    }
                )
            writer.writerow(row)


def main() -> None:
    r668 = load_r668()
    r668_report = json.loads(R668_REPORT.read_text(encoding="utf-8"))
    baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
    if len(baseline) != 1721:
        raise AssertionError(f"frozen baseline count changed: {len(baseline)} != 1721")
    if r668_report.get("result") != "POSITIVE_CONTROL_PASS":
        raise AssertionError("R668 positive control did not pass")
    frozen = r668_report.get("selected_threshold")
    if frozen != {"min_margin": FROZEN_MIN_MARGIN, "min_support": FROZEN_MIN_SUPPORT}:
        raise AssertionError(f"R668 frozen threshold changed: {frozen}")
    candidates = tuple(r668_report["eligibility"]["candidate_values"])
    if len(candidates) != 61 or len(set(candidates)) != 61:
        raise AssertionError("R668 candidate family must contain 61 unique values")
    candidate_set = frozenset(candidates)

    digitizations = (
        r668.load_digitization(
            "A", r668.FILES["A_lexicon"], r668.FILES["A_names"]
        ),
        r668.load_digitization(
            "B", r668.FILES["B_lexicon"], r668.FILES["B_names"]
        ),
    )
    inventory, contexts_by_target, corpus_audit = extract_inventory_and_contexts(
        baseline, candidate_set
    )
    inventory_by_sign = {row["sign"]: row for row in inventory}
    searched_signs = sorted(
        sign
        for sign, row in inventory_by_sign.items()
        if row["eligible"] or (row["primary_target"] and row["clean_contexts"] > 0)
    )
    records = [
        analyze_target(
            r668,
            sign,
            contexts_by_target[sign],
            candidates,
            digitizations,
            bool(inventory_by_sign[sign]["eligible"]),
        )
        for sign in searched_signs
    ]
    multiplicity = apply_multiplicity_and_decisions(records)

    files = {
        "linear_a_baseline": BASELINE,
        "r668_procedure": R668_SCRIPT,
        "r668_frozen_report": R668_REPORT,
        **{f"r668_{name}": path for name, path in r668.FILES.items()},
    }
    inputs = {
        name: {
            "path": path.relative_to(REPO).as_posix(),
            "sha256": sha256_file(path),
        }
        for name, path in files.items()
    }
    provisional = [
        record for record in records if record["decision"] == "PROVISIONAL_VALUE_CANDIDATE"
    ]
    primary_results = {
        sign: (
            next((record for record in records if record["sign"] == sign), None)
            or {
                "sign": sign,
                "decision": "PRIMARY_NO_CLEAN_CONTEXT",
                "claim_level": "OPAQUE_VALUE_ABSTAIN",
            }
        )
        for sign in PRIMARY_TARGETS
    }
    payload = {
        "round": 669,
        "title": "Frozen Linear B masked-value recovery procedure deployed on Linear A numbered signs",
        "result": (
            "PROVISIONAL_VALUE_CANDIDATE_PRESENT"
            if provisional
            else "NO_PROVISIONAL_VALUE_CANDIDATE"
        ),
        "claim_ceiling": "PROVISIONAL_PHONETIC_FEATURE_OR_VALUE_ONLY_NEVER_READ",
        "corpus_mutation": False,
        "seed": SEED,
        "simulations": N_SIM,
        "software": {"python": sys.version.split()[0], "stdlib_only": True},
        "inputs": inputs,
        "frozen_r668": {
            "result": r668_report["result"],
            "candidate_values": list(candidates),
            "candidate_count": len(candidates),
            "threshold": frozen,
            "threshold_retuned_on_linear_a": False,
            "score": "leave-exact-word-out one-terminal-relative; bidirectional normalized mean",
        },
        "preregistered_primary_targets": list(PRIMARY_TARGETS),
        "population_rule": "all signs with >=2 clean contexts, >=2 forms, >=2 face-collapsed physical objects; primary targets retained if any clean context",
        "corpus_audit": corpus_audit,
        "inventory": inventory,
        "searched_signs": searched_signs,
        "multiplicity": multiplicity,
        "promotion_rule": {
            "frozen_min_direction_support": FROZEN_MIN_SUPPORT,
            "frozen_min_relative_margin": FROZEN_MIN_MARGIN,
            "same_directional_winner": True,
            "minimum_common_discovery_contexts_forms_objects_sites": 2,
            "heldout_unseen_form_and_object_in_both_digitizations": True,
            "complete_leave_one_object_stability": True,
            "candidate_and_sign_holm_alpha": ALPHA,
            "maximum_claim": "PROVISIONAL_VALUE_CANDIDATE; never READ/gloss/language",
        },
        "primary_results": primary_results,
        "values": records,
        "limits": [
            "Linear A and Linear B need not encode the same language or preserve every sign value.",
            "The two Linear B digitizations overlap heavily and are paired targets, not independent corpora.",
            "Exact Linear B homographs and name-slot matches are leakage/onomasticon diagnostics only and have zero primary weight.",
            "The one-terminal-relative model tests a narrow formal pattern, not meaning.",
            "Standalone, logographic, numerical, ligatured, damaged, uncertain, or multi-numbered-sign items are outside the primary population.",
            "No result reaches READ, supplies a gloss, identifies a language, or mutates the corpus.",
        ],
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
    )
    write_tsv(inventory, records)

    eligible = [row for row in inventory if row["eligible"]]
    lines = [
        "=" * 78,
        "R669 -- FROZEN LINEAR-B MASKED-VALUE PROCEDURE ON LINEAR A",
        "=" * 78,
        "",
        "CLAIM CEILING: provisional phonetic feature/value only; never READ/gloss/language.",
        "No corpus or translation mutation.",
        "",
        "FROZEN TRANSFER",
        f"  R668 result={r668_report['result']}; candidates={len(candidates)}; min support={FROZEN_MIN_SUPPORT}; margin={FROZEN_MIN_MARGIN:.2f}; no LA retuning.",
        f"  Seed={SEED}; paired-label simulations={N_SIM}; Python={sys.version.split()[0]}; stdlib only.",
        "  Exact Linear B homographs/name slots are diagnostics only and contribute zero primary score.",
        "",
        "LINEAR A CENSUS",
        f"  Baseline records={corpus_audit['baseline_records']}; numbered sign types={corpus_audit['raw_numbered_sign_types']}.",
        f"  Clean face-collapsed in-word contexts={corpus_audit['clean_context_tuples']}; eligible signs={len(eligible)}; searched signs={len(records)}.",
        f"  Look-elsewhere family={multiplicity['candidate_tests']} sign/candidate pairs plus {multiplicity['sign_max_tests']} sign maxima.",
        "",
        "PREREGISTERED PRIMARY TARGETS",
    ]
    for sign in PRIMARY_TARGETS:
        item = inventory_by_sign[sign]
        record = next((row for row in records if row["sign"] == sign), None)
        if record is None:
            lines.append(
                f"  {sign}: clean={item['clean_contexts']}, objects={item['clean_physical_objects']}, forms={item['clean_forms']} -> PRIMARY_NO_CLEAN_CONTEXT"
            )
            continue
        lines.append(
            f"  {sign}: clean={record['contexts']}, objects={record['physical_objects']}, "
            f"winner={record['top_candidate']}, min-support={record['frozen_min_direction_support']}, "
            f"margin={record['relative_margin']:.3f}, heldout-common={record['validation_common_support']['contexts']} "
            f"-> {record['decision']}"
        )
    lines.extend(["", "EXHAUSTIVE SEARCHED POPULATION"])
    for record in records:
        lines.append(
            f"  {record['sign']}: {record['top_candidate']} support={record['frozen_min_direction_support']} "
            f"margin={record['relative_margin']:.3f} dirs={int(record['directional_top_agreement'])} "
            f"objects/sites={record['discovery_common_support']['physical_objects']}/{record['discovery_common_support']['sites']} "
            f"validation={record['validation_common_support']['contexts']} -> {record['decision']}"
        )
    lines.extend(
        [
            "",
            "VERDICT",
            f"  {payload['result']}.",
            f"  Provisional candidates={len(provisional)}. All non-passing signs remain opaque/abstained.",
            "  Exact homographs cannot rescue a primary-score failure.",
            "",
            "INPUT HASHES",
            *[
                f"  {name}: {item['sha256']}  {item['path']}"
                for name, item in sorted(inputs.items())
            ],
            "",
            "Outputs:",
            f"  {OUT_JSON.relative_to(REPO).as_posix()}",
            f"  {OUT_TSV.relative_to(REPO).as_posix()}",
        ]
    )
    OUT_TEXT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
