#!/usr/bin/env python3
"""R633: direct corpus audit of named hypotheses in *The Wor(l)ds of Linear A*.

The source is a useful, peer-reviewed collection of explicit proposals.  This
round converts the proposals that can be tested locally into frozen sign-string
claims, then keeps three evidential layers separate:

* formal recurrence or order in conventional transliteration labels;
* source and selection uncertainty;
* semantic, phonetic, grammatical, or language-family interpretation.

No conventional sign label is treated as a demonstrated sound value.
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable, Sequence

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from linear_a_research import (  # noqa: E402
    Document,
    Occurrence,
    build_occurrences,
    effective_site,
    extract_content,
    extract_words,
    frequency_bin,
    load_documents,
    normalise_id,
    normalise_token,
    write_json,
)

ROUND = "r633"
DEFAULT_CLAIMS = ROOT / "data" / "provenance" / "r633_wola_named_form_claims.tsv"
DEFAULT_SOURCE = ROOT / "data" / "provenance" / "r633_wola_source.json"
DEFAULT_UNDERDOTS = ROOT / "data" / "external" / "zolden" / "underdots.tsv"
DEFAULT_DIVERGENCES = ROOT / "data" / "external" / "zolden" / "divergences.tsv"
DEFAULT_FORMULA_REPORT = ROOT / "reports" / "r626" / "formula_deletion_grammar.json"
DEFAULT_AFFIX_REPORT = ROOT / "reports" / "r627" / "affix_productivity.tsv"
DEFAULT_THERA_OVERLAY = ROOT / "reports" / "r631" / "sigla_thera_overlay.json"
RESULT = ROOT / "analysis" / "r633_wola_named_hypotheses_results.txt"
REPORT = ROOT / "reports" / ROUND / "wola_hypothesis_audit.json"
NAMED_TSV = ROOT / "reports" / ROUND / "named_form_audit.tsv"
VSO_TSV = ROOT / "reports" / ROUND / "vso_model_comparison.tsv"
ACROPHONIC_TSV = ROOT / "reports" / ROUND / "acrophonic_audit.tsv"

ROUNDEL_TARGETS = {
    "HTWC3024": "A-RA-TU-ME",
    "GOWC1A": "A-SA-SU-MA-I-SE",
    "MAWC5": "A-SA-DA-KA",
    "ZAWC2": "A-TI-KA-A-DU-KO-MI",
}

ACROPHONIC_CLAIMS = (
    ("SA", "AB31", "AB31", "flax", "sa-", "Linear A label collides with the proposed one-sign syllabogram"),
    ("NI", "AB30", "AB30", "fig", "ni-", "later Cretan gloss nikyleon is external compatibility, not a Bronze Age control"),
    ("CROC", "*144", "B33", "saffron", "ra3-", "source says the pictogram is documented in Cretan Hieroglyphic, not Linear A"),
    ("OVIS", "AB106", "AB21", "sheep", "qi-", "no independently deciphered Minoan commodity word"),
    ("CAP", "AB107", "AB22", "goat", "mi-?", "later Greek gloss miklas is external compatibility, not a Bronze Age control"),
    ("BOS", "AB109", "AB23", "ox", "mu-", "no independently deciphered Minoan commodity word"),
    ("SUS", "AB108", "AB85", "pig", "au-", "no independently deciphered Minoan commodity word"),
    ("FAR", "AB129", "AB65", "flour?", "ju-?", "commodity identification and proposed initial are both uncertain"),
)


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_tsv(path: Path, rows: Sequence[dict[str, Any]], fields: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in fields})


def components(token: str) -> tuple[str, ...]:
    return tuple(part for part in normalise_token(token).split("-") if part)


def longest_common_contiguous(left: str, right: str) -> tuple[int, tuple[str, ...]]:
    """Return the longest shared contiguous sign-label sequence."""
    a, b = components(left), components(right)
    best: tuple[str, ...] = ()
    for i in range(len(a)):
        for j in range(len(b)):
            length = 0
            while i + length < len(a) and j + length < len(b) and a[i + length] == b[j + length]:
                length += 1
            candidate = a[i:i + length]
            if len(candidate) > len(best) or (len(candidate) == len(best) and candidate < best):
                best = candidate
    return len(best), best


def bh_adjust(p_values: Sequence[float]) -> list[float]:
    if not p_values:
        return []
    ordered = sorted(enumerate(p_values), key=lambda item: item[1])
    adjusted = [1.0] * len(p_values)
    running = 1.0
    total = len(p_values)
    for reverse_rank, (index, value) in enumerate(reversed(ordered), start=1):
        rank = total - reverse_rank + 1
        running = min(running, value * total / rank)
        adjusted[index] = min(1.0, running)
    return adjusted


def load_exact_flags(
    underdots_path: Path,
    divergences_path: Path,
) -> tuple[set[tuple[str, str]], set[str]]:
    underdots: set[tuple[str, str]] = set()
    if underdots_path.exists():
        for row in read_tsv(underdots_path):
            underdots.add((normalise_id(row.get("doc_id", "")), normalise_token(row.get("norm", ""))))
    divergence_docs: set[str] = set()
    if divergences_path.exists():
        for row in read_tsv(divergences_path):
            for key in ("doc_id", "document", "id", "siglum"):
                if row.get(key):
                    divergence_docs.add(normalise_id(row[key]))
                    break
    return underdots, divergence_docs


def matched_pair_tail(
    observed_left: str,
    observed_right: str,
    observed_run: int,
    type_counts: Counter[str],
    buckets: dict[tuple[int, str], list[str]],
) -> dict[str, Any]:
    left_key = (len(components(observed_left)), frequency_bin(type_counts[observed_left]))
    right_key = (len(components(observed_right)), frequency_bin(type_counts[observed_right]))
    left_bucket, right_bucket = buckets[left_key], buckets[right_key]
    if left_key == right_key:
        pairs: Iterable[tuple[str, str]] = itertools.combinations(left_bucket, 2)
    else:
        pairs = itertools.product(left_bucket, right_bucket)
    eligible = 0
    extreme = 0
    for left, right in pairs:
        if left == right:
            continue
        eligible += 1
        run, _ = longest_common_contiguous(left, right)
        extreme += run >= observed_run
    p_value = (extreme + 1) / (eligible + 1) if eligible else 1.0
    return {
        "length_frequency_signature": [left_key, right_key],
        "eligible_pairs": eligible,
        "tail_pairs": extreme,
        "empirical_p": p_value,
    }


def audit_named_forms(
    claims: Sequence[dict[str, str]],
    occurrences: Sequence[Occurrence],
    underdots: set[tuple[str, str]],
    divergence_docs: set[str],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    index: dict[str, list[Occurrence]] = defaultdict(list)
    for occurrence in occurrences:
        index[occurrence.token].append(occurrence)
    type_counts = Counter({token: len(rows) for token, rows in index.items()})
    buckets: dict[tuple[int, str], list[str]] = defaultdict(list)
    for token, count in type_counts.items():
        buckets[(len(components(token)), frequency_bin(count))].append(token)
    for values in buckets.values():
        values.sort()

    rows: list[dict[str, Any]] = []
    controls: dict[str, Any] = {}
    raw_p_values: list[float] = []
    for claim in claims:
        forms = [normalise_token(form) for form in claim["forms"].split(";") if form.strip()]
        pair_results = []
        for left, right in itertools.combinations(forms, 2):
            run, shared = longest_common_contiguous(left, right)
            control = matched_pair_tail(left, right, run, type_counts, buckets) if left in type_counts and right in type_counts else {
                "eligible_pairs": 0,
                "tail_pairs": 0,
                "empirical_p": 1.0,
                "length_frequency_signature": [],
            }
            pair_results.append({
                "left": left,
                "right": right,
                "run": run,
                "shared": "-".join(shared),
                "matched_control": control,
            })
        found = [form for form in forms if form in index]
        missing = [form for form in forms if form not in index]
        form_occurrences = [occurrence for form in forms for occurrence in index.get(form, [])]
        flagged = [
            occurrence for occurrence in form_occurrences
            if (occurrence.doc_id, occurrence.token) in underdots or occurrence.doc_id in divergence_docs
        ]
        min_run = min((pair["run"] for pair in pair_results), default=0)
        strongest = max(pair_results, key=lambda pair: (pair["run"], pair["shared"]), default=None)
        group_p = max((pair["matched_control"]["empirical_p"] for pair in pair_results), default=1.0)
        raw_p_values.append(group_p)
        status = (
            "SOURCE_FORM_SET_NOT_FULLY_REPRODUCED"
            if missing
            else
            "CENTRAL_BIGRAM_RECURRENT_SEMANTICS_UNIDENTIFIED"
            if claim["category"] == "central_root_group"
            else "DESCRIPTIVE_SHARED_SEQUENCE_NO_HELDOUT"
            if strongest and strongest["run"] >= 4
            else "DESCRIPTIVE_FORMAL_RESEMBLANCE_ONLY"
        )
        row = {
            "claim_id": claim["claim_id"],
            "category": claim["category"],
            "form_count": len(forms),
            "exact_forms_found": len(found),
            "missing_forms": ";".join(missing),
            "corpus_occurrences": len(form_occurrences),
            "sites": ";".join(sorted({effective_site(item) for item in form_occurrences})),
            "flagged_occurrences": len(flagged),
            "minimum_pairwise_run": min_run,
            "strongest_pairwise_run": strongest["run"] if strongest else 0,
            "strongest_shared_sequence": strongest["shared"] if strongest else "",
            "four_sign_run_observed": bool(strongest and strongest["run"] >= 4),
            "matched_empirical_p": group_p,
            "bh_q": 1.0,
            "status": status,
            "source_pages": claim["source_pages"],
            "source_claim": claim["source_claim"],
            "source_notes": claim["notes"],
        }
        rows.append(row)
        controls[claim["claim_id"]] = pair_results

    for row, q_value in zip(rows, bh_adjust(raw_p_values)):
        row["bh_q"] = q_value
    return rows, {
        "claim_pair_controls": controls,
        "control_design": (
            "Exact enumeration over corpus word-type pairs matched on both sign length and frequency bin. "
            "Claim-level p is the maximum pairwise tail probability for multi-form groups. BH q-values are "
            "descriptive only because the published forms were selected after inspecting the corpus."
        ),
    }


def audit_i301_root(
    claims: Sequence[dict[str, str]],
    occurrences: Sequence[Occurrence],
) -> dict[str, Any]:
    source_row = next(row for row in claims if row["claim_id"] == "WOLA31")
    source_forms = [normalise_token(form) for form in source_row["forms"].split(";")]
    word_types = sorted({occurrence.token for occurrence in occurrences})
    type_sites: dict[str, set[str]] = defaultdict(set)
    for occurrence in occurrences:
        type_sites[occurrence.token].add(effective_site(occurrence))

    bigram_types: dict[tuple[str, str], set[str]] = defaultdict(set)
    internal_types: dict[tuple[str, str], set[str]] = defaultdict(set)
    for token in word_types:
        signs = components(token)
        for index in range(len(signs) - 1):
            bigram = signs[index:index + 2]
            bigram_types[bigram].add(token)
            if index > 0 and index + 2 < len(signs):
                internal_types[bigram].add(token)

    target = ("I", "*301")
    literal_source_forms = [
        form for form in source_forms
        if any(components(form)[index:index + 2] == target for index in range(len(components(form)) - 1))
    ]
    nonliteral_source_forms = [form for form in source_forms if form not in literal_source_forms]
    target_types = sorted(bigram_types.get(target, set()))
    target_internal = len(internal_types.get(target, set()))
    target_fraction = target_internal / len(target_types) if target_types else 0.0
    eligible = []
    for bigram, types in bigram_types.items():
        if len(types) < len(literal_source_forms):
            continue
        internal = len(internal_types.get(bigram, set()))
        eligible.append({
            "bigram": "-".join(bigram),
            "type_support": len(types),
            "internal_type_support": internal,
            "internal_fraction": internal / len(types),
        })
    tail = sum(
        row["internal_fraction"] >= target_fraction and row["type_support"] >= len(target_types)
        for row in eligible
    )
    rank_p = (tail + 1) / (len(eligible) + 1) if eligible else 1.0
    return {
        "source_forms": source_forms,
        "source_forms_exactly_found": [form for form in source_forms if form in set(word_types)],
        "source_forms_with_literal_i_301": literal_source_forms,
        "source_forms_without_literal_i_301": nonliteral_source_forms,
        "all_corpus_types_containing_i_301": target_types,
        "type_support": len(target_types),
        "internal_type_support": target_internal,
        "sites": sorted({site for token in target_types for site in type_sites[token]}),
        "eligible_bigrams_with_at_least_literal_source_support": len(eligible),
        "post_selection_internality_rank_p": rank_p,
        "selection_warning": (
            "The I-*301 bigram and seven forms were selected from the same corpus. The rank is an exploratory "
            "recurrence control, not a held-out test of verbhood or linguistic affiliation."
        ),
        "formal_verdict": "CENTRAL_BIGRAM_RECURRENT",
        "semantic_verdict": "VERBHOOD_AND_LANGUAGE_FAMILY_NOT_IDENTIFIED",
    }


def document_word_map(documents: Sequence[Document]) -> dict[str, list[str]]:
    return {document.doc_id: extract_words(document.text) for document in documents}


def audit_vso(documents: Sequence[Document], formula_report_path: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    formula = json.loads(formula_report_path.read_text(encoding="utf-8"))
    words = document_word_map(documents)
    tl_words = words.get("TLZA1", [])
    sy_words = words.get("SYZA2", [])
    orders = ("VSO", "VOS", "SVO", "SOV", "OVS", "OSV")
    model_rows = [{
        "role_order": order,
        "ordered_formula_documents": formula["formula_documents"],
        "structural_pairwise_comparisons": formula["pairwise_comparisons"],
        "structural_inversions": formula["inversions"],
        "structural_order_score": formula["pairwise_comparisons"] - formula["inversions"],
        "free_role_relabelling": True,
        "independent_role_identification": False,
    } for order in orders]
    report = {
        "source_exemplars": ["TLZa1", "SYZa2"],
        "ordered_formula_documents": formula["formula_documents"],
        "pairwise_comparisons": formula["pairwise_comparisons"],
        "inversions": formula["inversions"],
        "local_tlza1_words": tl_words,
        "local_syza2_words": sy_words,
        "tlza1_source_local_discrepancy": {
            "source_form": "U-NA-KA-NA-SI",
            "local_form": "U-NA-KA-NA",
            "present": "U-NA-KA-NA-SI" not in tl_words and "U-NA-KA-NA" in tl_words,
        },
        "syza2_segmentation_dependency": {
            "source_words": ["JA-SU-MA-TU", "OLIV", "U-NA-KA-NA-SI", "OLE"],
            "local_concatenated_forms": ["JA-SU-MA-TU-OLIV", "U-NA-KA-NA-SI-OLE"],
            "present": "JA-SU-MA-TU-OLIV" in sy_words or "U-NA-KA-NA-SI-OLE" in sy_words,
        },
        "independent_semantic_anchors": {"verb": 0, "subject": 0, "commodity_object": 1},
        "held_out_sentence_level_semantic_validations": 0,
        "model_count": len(model_rows),
        "all_models_same_structural_score": len({row["structural_order_score"] for row in model_rows}) == 1,
        "verdict": "ORDERED_FORMULA_CONFIRMED_VSO_NOT_IDENTIFIED",
        "interpretive_note": (
            "The five-slot formula order is stable, but relabelling structural slots as V, S, or O leaves the "
            "same corpus score. The commodity sign in SYZa2 does not independently identify the other roles."
        ),
    }
    return report, model_rows


def audit_roundel_a(documents: Sequence[Document]) -> dict[str, Any]:
    roundels = [document for document in documents if "roundel" in document.support.lower()]
    first_words = {
        document.doc_id: extract_words(document.text)[0]
        for document in roundels if extract_words(document.text)
    }
    begins_a = {doc_id: word for doc_id, word in first_words.items() if word.startswith("A-")}
    exact = begins_a == ROUNDEL_TARGETS
    opportunity_records = len(first_words)
    conditional_p = (
        1 / math.comb(opportunity_records, len(ROUNDEL_TARGETS))
        if exact and opportunity_records >= len(ROUNDEL_TARGETS)
        else 1.0
    )
    sites = {
        document.doc_id: document.site.strip().upper()
        for document in roundels if document.doc_id in ROUNDEL_TARGETS
    }
    return {
        "roundel_records": len(roundels),
        "roundels_with_parsable_multisign_word": len(first_words),
        "conditional_opportunity_records": opportunity_records,
        "first_multisign_words_beginning_a": begins_a,
        "target_forms": ROUNDEL_TARGETS,
        "target_match_exact": exact,
        "target_sites": sites,
        "independent_site_count": len({site for site in sites.values() if site}),
        "raw_conditional_probability": conditional_p,
        "selection_warning": (
            "The 1/C(N_parsable,4) value conditions on the 61 roundels with a parsable first multi-sign word "
            "and was calculated after the four forms were noticed. There is no held-out roundel set and "
            "corpus completeness is source-dependent."
        ),
        "verdict": "EXPLORATORY_STRONG_PATTERN_NO_HELDOUT" if exact else "SOURCE_PATTERN_NOT_REPRODUCED",
    }


def logogram_component(token: str, label: str) -> bool:
    for part in token.upper().split("+"):
        if part == label:
            return True
        if label in {"OVIS", "CAP", "BOS", "SUS", "FAR"} and part in {label + "F", label + "M"}:
            return True
    return False


def audit_acrophony(
    documents: Sequence[Document],
    thera_overlay: dict[str, Any],
) -> list[dict[str, Any]]:
    content_rows = [
        (document.doc_id, token)
        for document in documents
        for token in extract_content(document.text)
    ]
    rows = []
    overlay_logograms = [
        sign_code.upper()
        for artifact in thera_overlay.values()
        for face in artifact.get("faces", [])
        for sign_code, role in zip(face.get("sign_codes", []), face.get("sign_roles", []))
        if role == "LOGOGRAM"
    ]
    for label, logogram_code, syllabogram_code, referent, proposed, note in ACROPHONIC_CLAIMS:
        hits = [(doc_id, token) for doc_id, token in content_rows if logogram_component(token, label)]
        overlay_hits = [
            code for code in overlay_logograms
            if code == syllabogram_code.upper() or code.startswith(syllabogram_code.upper())
        ]
        if label in {"SA", "NI"}:
            verdict = "LABEL_COLLISION_NO_INDEPENDENT_ACROPHONIC_TEST"
        elif not hits:
            verdict = "NO_LINEAR_A_ATTESTATION_IN_BASELINE"
        else:
            verdict = "LOGOGRAM_ATTESTED_NO_INDEPENDENT_MINOAN_WORD"
        rows.append({
            "logogram_label": label,
            "linear_b_logogram_code": logogram_code,
            "proposed_syllabogram_code": syllabogram_code,
            "proposed_referent": referent,
            "proposed_initial": proposed,
            "matching_content_occurrences": len(hits),
            "matching_documents": len({doc_id for doc_id, _ in hits}),
            "observed_labels": ";".join(sorted({token for _, token in hits})),
            "r631_sigla_logogram_hits": len(overlay_hits),
            "r631_sigla_sign_codes": ";".join(sorted(overlay_hits)),
            "verdict": verdict,
            "control_note": note,
        })
    return rows


def audit_global_affix_control(path: Path) -> dict[str, Any]:
    rows = read_tsv(path)
    passes = [row for row in rows if row.get("productivity_gate", "").lower() == "true"]
    prefix_a = next((row for row in rows if row.get("orientation") == "prefix" and row.get("affix") == "A"), None)
    return {
        "registered_tests": len(rows),
        "productivity_gates_passed": len(passes),
        "prefix_a": prefix_a,
        "verdict": "NO_GENERAL_HELDOUT_AFFIX_PRODUCTIVITY",
    }


def run(
    claims_path: Path = DEFAULT_CLAIMS,
    source_path: Path = DEFAULT_SOURCE,
    underdots_path: Path = DEFAULT_UNDERDOTS,
    divergences_path: Path = DEFAULT_DIVERGENCES,
    formula_report_path: Path = DEFAULT_FORMULA_REPORT,
    affix_report_path: Path = DEFAULT_AFFIX_REPORT,
    thera_overlay_path: Path = DEFAULT_THERA_OVERLAY,
) -> dict[str, Any]:
    claims = read_tsv(claims_path)
    source = json.loads(source_path.read_text(encoding="utf-8"))
    documents, loader = load_documents()
    occurrences = build_occurrences(documents)
    thera_overlay = json.loads(thera_overlay_path.read_text(encoding="utf-8"))
    underdots, divergence_docs = load_exact_flags(underdots_path, divergences_path)

    named_rows, named_controls = audit_named_forms(claims, occurrences, underdots, divergence_docs)
    i301 = audit_i301_root(claims, occurrences)
    vso, vso_rows = audit_vso(documents, formula_report_path)
    roundel = audit_roundel_a(documents)
    acrophonic_rows = audit_acrophony(documents, thera_overlay)
    affix_control = audit_global_affix_control(affix_report_path)

    status_counts = Counter(row["status"] for row in named_rows)
    report = {
        "round": ROUND,
        "source": source,
        "loader": loader,
        "claim_inventory": {
            "claims": len(claims),
            "named_status_counts": dict(sorted(status_counts.items())),
            "all_claims_post_selection": True,
        },
        "named_form_audit": named_rows,
        "named_form_controls": named_controls,
        "i_301_audit": i301,
        "vso_audit": vso,
        "roundel_a_audit": roundel,
        "acrophonic_audit": acrophonic_rows,
        "acrophonic_interpretive_boundary": (
            "The source itself describes pictographic and acrophonic origins as increasingly speculative. "
            "The r631 source overlay adds AB21f and AB22f logogram attestations, but supplies no independently "
            "known Minoan commodity word with which to test qi- or mi-."
        ),
        "global_heldout_affix_control": affix_control,
        "promotion_verdict": "NO_LEXICAL_PHONETIC_GRAMMATICAL_OR_LANGUAGE_FAMILY_PROMOTION",
        "research_verdict": (
            "Formal shared sequences and the ordered offering-formula skeleton reproduce. The four-site roundel "
            "A-pattern is a strong exploratory lead. None has an independent held-out semantic identification."
        ),
    }

    fields = [
        "claim_id", "category", "form_count", "exact_forms_found", "missing_forms",
        "corpus_occurrences", "sites", "flagged_occurrences", "minimum_pairwise_run",
        "strongest_pairwise_run", "strongest_shared_sequence", "four_sign_run_observed",
        "matched_empirical_p", "bh_q", "status", "source_pages", "source_claim", "source_notes",
    ]
    write_tsv(NAMED_TSV, named_rows, fields)
    write_tsv(VSO_TSV, vso_rows, list(vso_rows[0]))
    write_tsv(ACROPHONIC_TSV, acrophonic_rows, list(acrophonic_rows[0]))
    write_json(REPORT, report)
    RESULT.write_text(render_results(report), encoding="utf-8")
    return report


def render_results(report: dict[str, Any]) -> str:
    inventory = report["claim_inventory"]
    i301 = report["i_301_audit"]
    vso = report["vso_audit"]
    roundel = report["roundel_a_audit"]
    acro = report["acrophonic_audit"]
    heldout = report["global_heldout_affix_control"]
    exact_forms = sum(row["exact_forms_found"] for row in report["named_form_audit"])
    total_forms = sum(row["form_count"] for row in report["named_form_audit"])
    return "\n".join([
        "R633 - 2026 named-hypothesis audit",
        "====================================",
        f"Source: {report['source']['title']} ({report['source']['volume_imprint_year']} volume; online {report['source']['online_publication_year']})",
        f"Claims/forms: {inventory['claims']} claims; {exact_forms}/{total_forms} exact source forms reproduced in the frozen corpus",
        f"I-*301: {i301['type_support']} corpus types across {len(i301['sites'])} sites; recurrence reproduced, verbhood/family not identified",
        f"Formula: {vso['ordered_formula_documents']} documents, {vso['pairwise_comparisons']} ordered comparisons, {vso['inversions']} inversions; VSO not identified",
        f"Roundel A-: {len(roundel['first_multisign_words_beginning_a'])}/"
        f"{roundel['roundels_with_parsable_multisign_word']} parsable-first-word records "
        f"({roundel['roundel_records']} total); exact four targets={roundel['target_match_exact']}; "
        f"raw conditional p={roundel['raw_conditional_probability']:.8g}",
        f"Acrophony: {len(acro)} commodity-label proposals; 0 independently deciphered Minoan word controls",
        f"Global held-out affix control: {heldout['productivity_gates_passed']}/{heldout['registered_tests']} gates passed",
        f"Promotion: {report['promotion_verdict']}",
        "",
        "Interpretation boundary: conventional sign labels and formal order are testable; English glosses, phonetic values, syntactic roles, and language-family assignments are not supplied by recurrence alone.",
        "",
    ])


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--claims", type=Path, default=DEFAULT_CLAIMS)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--underdots", type=Path, default=DEFAULT_UNDERDOTS)
    parser.add_argument("--divergences", type=Path, default=DEFAULT_DIVERGENCES)
    parser.add_argument("--formula-report", type=Path, default=DEFAULT_FORMULA_REPORT)
    parser.add_argument("--affix-report", type=Path, default=DEFAULT_AFFIX_REPORT)
    parser.add_argument("--thera-overlay", type=Path, default=DEFAULT_THERA_OVERLAY)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    report = run(
        args.claims,
        args.source,
        args.underdots,
        args.divergences,
        args.formula_report,
        args.affix_report,
        args.thera_overlay,
    )
    print(render_results(report), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
