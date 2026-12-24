#!/usr/bin/env python3
"""R663 -- *118 dual-deployment and terminal-network dossier.

R662 finds that *118 alone passes the held-out deployment gate, at the ceiling
`SYLLABOGRAM_CONTROL_LIKE_DEPLOYMENT`.  This follow-up asks what the corpus can
actually say about that result.

It inventories every *118 occurrence, exact repeated complete forms, terminal
stem pairs, standalone quantified uses, and the cross-site *21F-*118 cluster.
Two finite-population hypergeometric tests are predeclared:

1. Is the number of terminal *118 stems also attested bare unusually high among
   all generic-star terminal extensions?
2. Is the number of repeated complete *118 forms unusually high among the same
   terminal-extension inventory?

The maximum result is an unnamed BOUND/DUAL-DEPLOYMENT FUNCTION candidate.  A
phonetic value, gloss, named suffix, or language claim is prohibited.

Since R757 (2026-12-24) the page begins with a note on the corrected corpus and on
the sign's use in Linear B (NOTE), has a paragraph on the latter (IN_LINEAR_B), and
keeps the section that R669 had added by hand and that a new run had taken out.
The results file and the reports did not change.
"""
from __future__ import annotations

import csv
import importlib.util
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[1]
ANALYSIS = ROOT / "analysis"
OUT = ANALYSIS / "r663_star118_function_dossier_results.txt"
OUT_JSON = ROOT / "reports/r663/star118_function_dossier.json"
OUT_TSV = ROOT / "reports/r663/star118_occurrences.tsv"
OUT_PRED = ROOT / "reports/r663/P41_P42_star118_predictions.json"
OUT_MD = ROOT / "STAR118_DOSSIER.md"
MANUAL_MARKER = "<!-- manual sections below are preserved by r663 -->"
TARGET = "*118"
ROUND = "r663"
# What the round did not consider; the first stands at the head of the page.
NOTE = (
    "> **Round R663 (August 2026), on the uncorrected text.** In the corrected corpus "
    "the sign stands alone six times and not three, each time with a number, and 20 "
    "times in words. In Linear B the same sign, a pair of scales, is the largest unit "
    "of weight, the talent of about 29 kg, and J. Younger takes Linear A's lone `*118` "
    "so, with a question mark. This dossier did not consider that; it would fit its "
    "first model. It speaks for it that three of the four tablets with the lone sign "
    "(HT 12, HT 24, HT 38) also have the sign for wool or for cloth, which the digital "
    "text has on five tablets in all (J. Younger finds cloth on two more; counted "
    "afterwards). What holds today: [`PAPER.md`](PAPER.md)."
)
IN_LINEAR_B = (
    "**In Linear B** `*118` is the talent, the largest unit of weight. In the corrected",
    "corpus of Linear A it stands by itself before a number at HT 12, HT 24b (three",
    "times), HT 38 and KN 2. J. Younger has it there as \"(TALENT?)\", and lineara.xyz",
    "glosses it \"talent\". That does not explain its use at the end of words such as",
    "`DA-SI-*118` (added by R757).",
)

spec = importlib.util.spec_from_file_location(
    "r662_star118_helpers", ANALYSIS / "r662_sign_deployment_classifier.py")
if spec is None or spec.loader is None:
    raise RuntimeError("cannot load R662 helper layer")
r662 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = r662
spec.loader.exec_module(r662)
r530 = r662.r530
DATA_PATH = ROOT / "data/lineara.xyz/inscriptions.json"


def hypergeom_tail(N: int, K: int, n: int, k: int) -> float:
    denominator = math.comb(N, n)
    return sum(
        math.comb(K, j) * math.comb(N - K, n - j)
        for j in range(k, min(n, K) + 1)
    ) / denominator


def normal_token(token: str) -> str:
    return r530.norm(token.replace(r530.DAMAGE, "").strip()).replace("'", "")


def token_index(data: dict[str, dict[str, Any]]) -> tuple[Counter, dict[str, set[str]],
                                                          dict[str, set[str]], dict[str, set[str]]]:
    counts: Counter = Counter()
    docs: dict[str, set[str]] = defaultdict(set)
    sites: dict[str, set[str]] = defaultdict(set)
    supports: dict[str, set[str]] = defaultdict(set)
    for record_id, record in data.items():
        for token in record.get("transliteratedWords") or []:
            if not isinstance(token, str) or token in r530.STRUCT or token == "\n":
                continue
            surface = normal_token(token)
            if not surface:
                continue
            counts[surface] += 1
            docs[surface].add(record_id)
            sites[surface].add(record.get("site") or "")
            supports[surface].add(r530.support_group(record.get("support") or ""))
    return counts, docs, sites, supports


def star_atom(value: str) -> str | None:
    atom = r662.canonical_atom(value)
    if atom and r530.STAR_RE.fullmatch(atom):
        return atom
    return None


def occurrence_contexts(data: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for record_id, record in data.items():
        lines: list[list[str]] = []
        current: list[str] = []
        for token in record.get("transliteratedWords") or []:
            if token == "\n":
                lines.append(current)
                current = []
            else:
                current.append(token)
        lines.append(current)
        for line_number, line in enumerate(lines, 1):
            content = [
                token for token in line
                if isinstance(token, str) and token not in r530.STRUCT
                and token != "\n" and token.strip()
            ]
            for token_index, token in enumerate(content):
                atoms = r662.token_atoms(token)
                for atom_index, atom in enumerate(atoms):
                    if atom != TARGET:
                        continue
                    if len(atoms) == 1:
                        position = "standalone"
                    elif atom_index == 0:
                        position = "initial"
                    elif atom_index == len(atoms) - 1:
                        position = "final"
                    else:
                        position = "medial"
                    rows.append({
                        "record": record_id,
                        "site": record.get("site") or "",
                        "support": record.get("support") or "",
                        "support_group": r530.support_group(record.get("support") or ""),
                        "period": record.get("context") or "",
                        "line": line_number,
                        "token": normal_token(token),
                        "sign_position": position,
                        "followed_by_numeral": (
                            token_index + 1 < len(content)
                            and r530.is_numeral(content[token_index + 1])
                        ),
                        "line_initial": token_index == 0,
                        "line_final": token_index == len(content) - 1,
                        "context": " | ".join(content),
                    })
    return rows


def terminal_inventory(counts: Counter) -> tuple[list[dict[str, Any]], dict[str, list[dict[str, Any]]]]:
    all_rows: list[dict[str, Any]] = []
    by_sign: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for token, occurrence_count in sorted(counts.items()):
        segments = token.split("-")
        if len(segments) < 2:
            continue
        terminal = star_atom(segments[-1])
        if not terminal:
            continue
        stem = "-".join(segments[:-1])
        row = {
            "terminal_sign": terminal,
            "extended_token": token,
            "stem": stem,
            "extended_occurrences": occurrence_count,
            "bare_occurrences": counts.get(stem, 0),
            "bare_attested": counts.get(stem, 0) > 0,
            "complete_form_repeated": occurrence_count >= 2,
        }
        all_rows.append(row)
        by_sign[terminal].append(row)
    return all_rows, by_sign


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    counts, docs, sites, supports = token_index(data)
    rows = occurrence_contexts(data)
    inventory, by_sign = terminal_inventory(counts)
    target_terminal = by_sign[TARGET]

    position_counts = Counter(row["sign_position"] for row in rows)
    token_counts = Counter(row["token"] for row in rows)
    repeated_forms = [
        {
            "token": token,
            "occurrences": count,
            "documents": sorted(docs[token]),
            "sites": sorted(sites[token]),
            "support_groups": sorted(supports[token]),
        }
        for token, count in sorted(token_counts.items()) if count >= 2
    ]
    terminal_pairs = [row for row in target_terminal if row["bare_attested"]]

    N = len(inventory)
    K_bare = sum(row["bare_attested"] for row in inventory)
    K_repeat = sum(row["complete_form_repeated"] for row in inventory)
    n = len(target_terminal)
    k_bare = len(terminal_pairs)
    k_repeat = sum(row["complete_form_repeated"] for row in target_terminal)
    p_bare = hypergeom_tail(N, K_bare, n, k_bare)
    p_repeat = hypergeom_tail(N, K_repeat, n, k_repeat)

    standalone_quantified = [
        row for row in rows
        if row["sign_position"] == "standalone" and row["followed_by_numeral"]
    ]
    animal_cluster = [row for row in rows if row["token"] == "*21F-*118"]

    expected = {
        "occurrences": 26,
        "positions": {"standalone": 3, "initial": 2, "medial": 3, "final": 18},
        "terminal_types": 12,
        "bare_pairs": 4,
        "repeated_forms": 3,
        "standalone_quantified": 3,
        "animal_cluster": 3,
    }
    observed = {
        "occurrences": len(rows),
        "positions": dict(position_counts),
        "terminal_types": n,
        "bare_pairs": k_bare,
        "repeated_forms": k_repeat,
        "standalone_quantified": len(standalone_quantified),
        "animal_cluster": len(animal_cluster),
    }
    if observed != expected:
        raise SystemExit(f"ABORT: *118 census drift: expected {expected}; found {observed}")
    if (N, K_bare, K_repeat) != (72, 43, 7):
        raise SystemExit(f"ABORT: terminal-star universe drift: {(N, K_bare, K_repeat)}")

    bare_pairs = [
        {
            **row,
            "bare_documents": sorted(docs[row["stem"]]),
            "extended_documents": sorted(docs[row["extended_token"]]),
            "bare_sites": sorted(sites[row["stem"]]),
            "extended_sites": sorted(sites[row["extended_token"]]),
            "bare_support_groups": sorted(supports[row["stem"]]),
            "extended_support_groups": sorted(supports[row["extended_token"]]),
        }
        for row in terminal_pairs
    ]

    payload = {
        "round": ROUND,
        "status": "SCORED",
        "target": TARGET,
        "census": {
            **observed,
            "token_types": len(token_counts),
            "documents": len({row["record"] for row in rows}),
            "sites": sorted({row["site"] for row in rows}),
            "support_groups": sorted({row["support_group"] for row in rows}),
        },
        "repeated_complete_forms": repeated_forms,
        "terminal_bare_pairs": bare_pairs,
        "standalone_quantified": standalone_quantified,
        "animal_modifier_cluster": animal_cluster,
        "finite_population_tests": {
            "terminal_star_type_universe": N,
            "bare_attested_stems_in_universe": K_bare,
            "target_terminal_types": n,
            "target_bare_attested_stems": k_bare,
            "bare_pair_enrichment_p": p_bare,
            "repeated_complete_types_in_universe": K_repeat,
            "target_repeated_complete_types": k_repeat,
            "repeated_form_enrichment_p": p_repeat,
        },
        "verdict": "DUAL_DEPLOYMENT_CONFIRMED_PRODUCTIVE_SUFFIX_NOT_IDENTIFIED",
        "interpretation_ceiling": (
            "*118 has stable standalone-quantified and word-bound uses, with a "
            "strong final-position concentration and three repeated complete forms. "
            "The bare/extended network is not enriched and repeated-form evidence "
            "is suggestive but below conventional significance."
        ),
        "firewall": (
            "No phonetic value, gloss, named suffix, intrinsic sign class, or "
            "language-affiliation claim."
        ),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")

    fields = [
        "record", "site", "support", "support_group", "period", "line",
        "token", "sign_position", "followed_by_numeral", "line_initial",
        "line_final", "context",
    ]
    with OUT_TSV.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)

    predictions = {
        "round": ROUND,
        "predictions": [
            {
                "prediction_id": "P41",
                "frozen_after": "R663 corpus audit",
                "target": "next independent exact *21F-*118 occurrence",
                "prediction": (
                    "The occurrence remains in an animal/commodity-accounting "
                    "context rather than an unrelated ritual formula."
                ),
                "falsifier": (
                    "An authoritative independent occurrence in a clearly "
                    "non-animal, non-commodity context."
                ),
            },
            {
                "prediction_id": "P42",
                "frozen_after": "R663 corpus audit",
                "target": "authoritative palaeographic collation of *118",
                "prediction": (
                    "Standalone quantified and word-bound final uses remain one "
                    "canonical sign identity or a regular allographic family."
                ),
                "falsifier": (
                    "The two deployment modes resolve into different signs once "
                    "facsimiles and sign tables are collated."
                ),
            },
        ],
        "promotion_ceiling": "DUAL_DEPLOYMENT_FUNCTION_ONLY",
    }
    OUT_PRED.write_text(json.dumps(predictions, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")

    md = [
        "# `*118` dossier — dual deployment without a reading",
        "",
        NOTE,
        "",
        "R662 finds that `*118` behaves like the syllabogram control inventory,",
        "but deployment similarity cannot distinguish phonography from a bound",
        "morphographic element or polyvalence. R663 therefore audits the sign",
        "directly rather than assigning it a value.",
        "",
        "## Corpus surface",
        "",
        "- 26 sign occurrences in %d records." % len({row["record"] for row in rows}),
        "- 3 standalone, all directly quantified; 23 word-bound.",
        "- Bound positions: 2 initial, 3 medial, 18 final.",
        "- Repeated complete forms: `DA-SI-*118` ×4, `*21F-*118` ×3,",
        "  `I-QA-*118` ×2.",
        "- `*21F-*118` stands at Khania and at Zakros, each time on a tablet (the",
        "  digital text files the two tablets of Zakros as stone vessels), and keeps",
        "  an animal-class base.",
        "",
        *IN_LINEAR_B,
        "",
        "## Paradigm test",
        "",
        "Twelve terminal `-*118` types yield four stems also attested bare:",
        "`QA`, `*21F`, `A-SI`, and `DA`. That is not enriched against all",
        "terminal generic-star extensions (hypergeometric p = %.6f)." % p_bare,
        "Three repeated complete forms are suggestive but also below the",
        "registered threshold (p = %.6f)." % p_repeat,
        "",
        "## Verdict",
        "",
        "`*118` is securely a dual-deployment sign: it can stand alone as a",
        "quantified entry head and can occur inside longer expressions, strongly",
        "favoring final position. A productive suffix, sound value, and meaning",
        "are not identified. Competing models remain:",
        "",
        "1. phonographic sign plus homographic logogram use;",
        "2. bound morphographic/classifier element plus standalone category use;",
        "3. a polyvalent sign;",
        "4. palaeographic conflation to be split by authoritative collation.",
        "",
        "P41 and P42 are recorded under `reports/r663/`.",
        "",
    ]
    # Keep the hand-written section below the marker, as r659 does.
    page = "\n".join(md)
    if OUT_MD.exists():
        existing = OUT_MD.read_text(encoding="utf-8")
        if MANUAL_MARKER in existing:
            page = page.rstrip("\n") + "\n\n" + existing[existing.index(MANUAL_MARKER):]
    OUT_MD.write_text(page, encoding="utf-8")

    lines = [
        "=" * 78,
        "R663 -- *118 DUAL-DEPLOYMENT AND TERMINAL-NETWORK DOSSIER",
        "=" * 78,
        "",
        f"Occurrences / documents: {len(rows)} / {len({row['record'] for row in rows})}",
        "Positions: standalone 3; initial 2; medial 3; final 18.",
        f"Sites: {', '.join(sorted({row['site'] for row in rows}))}",
        f"Support groups: {', '.join(sorted({row['support_group'] for row in rows}))}",
        "",
        "REPEATED COMPLETE FORMS",
    ]
    for item in repeated_forms:
        lines.append(
            f"  {item['token']:<18} x{item['occurrences']}  "
            f"docs={','.join(item['documents'])}  sites={','.join(item['sites'])}"
        )
    lines.extend([
        "",
        "STANDALONE QUANTIFIED USES",
    ])
    for item in standalone_quantified:
        lines.append(f"  {item['record']}: {item['context']}")
    lines.extend([
        "",
        "FINITE-POPULATION TESTS",
        f"  terminal-star types N={N}; bare-paired K={K_bare}; *118 n={n}, k={k_bare}; p={p_bare:.8f}",
        f"  repeated types K={K_repeat}; *118 repeated k={k_repeat}; p={p_repeat:.8f}",
        "",
        "ADJUDICATION",
        "  DUAL_DEPLOYMENT_CONFIRMED_PRODUCTIVE_SUFFIX_NOT_IDENTIFIED",
        "  *118 is a word-bound/standalone deployment candidate, not a reading.",
        "  The final-position concentration and repeated forms justify priority",
        "  palaeographic and contextual work; they do not name a morpheme.",
        "",
        "PREDICTIONS",
        "  P41: a new *21F-*118 remains animal/commodity-contextual.",
        "  P42: plate collation preserves one *118 identity across deployment modes",
        "       or falsifies the dual-use analysis by splitting the sign.",
        "",
        "FIREWALL",
        "  No sound value, gloss, named suffix, READ, or affiliation claim.",
        "",
        "=" * 78,
        "END OF R663 RESULTS",
        "=" * 78,
        "",
    ])
    text = "\n".join(lines)
    OUT.write_text(text, encoding="utf-8")
    sys.stdout.write(text)


if __name__ == "__main__":
    main()
