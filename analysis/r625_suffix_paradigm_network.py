#!/usr/bin/env python3
"""R625: corpus-wide, held-out audit of suffix paradigms.

The round asks whether final syllabograms behave as detachable morphology
rather than as phonotactic endings.  It makes no phonetic, lexical, case,
or language-family assumption.  All nomination is corpus-wide and all
inference is corrected across the complete eligible ending inventory.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parents[1]
OUT_TXT = ROOT / "analysis/r625_suffix_paradigm_network_results.txt"
OUT_JSON = ROOT / "reports/r625/suffix_paradigm_network.json"
OUT_TSV = ROOT / "reports/r625/suffix_candidates.tsv"
SEED = 625_2026
N_PERM = 25_000

TEXT_KEYS = (
    "transliteratedWords", "transliteration", "transcription",
    "transliteratedText", "transliterated_text", "words", "text",
    "reading", "inscribedText", "inscriptionText",
)
ID_KEYS = ("id", "identifier", "siglum", "name", "document", "inscription")
SITE_KEYS = ("site", "findspot", "location", "provenance")
SUPPORT_KEYS = ("support", "object", "objectType", "medium", "type")
LOGOGRAMS = {
    "GRA", "OLIV", "OLE", "VIN", "FIC", "VIR", "MUL", "CAP",
    "OVI", "SUS", "BOS", "CYP", "HIDE", "TELA", "LANA", "AROM",
    "VAS", "WHEAT", "BARLEY", "OIL", "WINE", "FIG", "WOOL",
}
FRACTIONS = set("¼½¾⅓⅔⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞")
WORD_RE = re.compile(
    r"(?:\*\d{3}|[A-Z][A-Z0-9₂₃₄₅₆₇₈₉]*)"
    r"(?:[-+](?:\*\d{3}|[A-Z][A-Z0-9₂₃₄₅₆₇₈₉]*))*"
    r"|\d+(?:[./]\d+)?|[¼½¾⅓⅔⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞]"
)

@dataclass(frozen=True)
class Record:
    doc: str
    artifact: str
    site: str
    support: str
    tokens: tuple[str, ...]

@dataclass(frozen=True)
class Occurrence:
    word: str
    pieces: tuple[str, ...]
    doc: str
    artifact: str
    site: str
    support: str
    position: int
    n_words: int
    next_is_numeral: bool

    @property
    def final(self) -> bool:
        return self.position == self.n_words - 1

def norm_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, list):
        return " | ".join(filter(None, (norm_text(item) for item in value)))
    if isinstance(value, dict):
        # Prefer word-like values and never consume legacy translations.
        for key in ("transliteration", "transcription", "word", "text", "reading"):
            if key in value:
                return norm_text(value[key])
        return " | ".join(
            norm_text(v) for k, v in value.items()
            if "translated" not in k.lower() and "translation" not in k.lower()
        )
    return ""

def get_field(record: dict[str, Any], keys: Iterable[str]) -> str:
    for key in keys:
        if key in record and record[key] not in (None, "", []):
            return norm_text(record[key]).strip()
    lower = {str(k).lower(): k for k in record}
    for key in keys:
        original = lower.get(key.lower())
        if original is not None and record[original] not in (None, "", []):
            return norm_text(record[original]).strip()
    return ""

def candidate_record_sets(obj: Any, path: str = "root") -> list[tuple[str, list[tuple[str, dict[str, Any]]]]]:
    found: list[tuple[str, list[tuple[str, dict[str, Any]]]]] = []
    if isinstance(obj, list) and len(obj) >= 50 and sum(isinstance(x, dict) for x in obj) >= len(obj) * .8:
        found.append((path, [(str(i), x) for i, x in enumerate(obj) if isinstance(x, dict)]))
    if isinstance(obj, dict):
        dict_values = [(str(k), v) for k, v in obj.items() if isinstance(v, dict)]
        if len(dict_values) >= 50:
            found.append((path, dict_values))
        for key, value in obj.items():
            if isinstance(value, (dict, list)):
                found.extend(candidate_record_sets(value, f"{path}.{key}"))
    return found

def tokens_from_record(record: dict[str, Any]) -> tuple[str, ...]:
    candidates: list[tuple[int, int, str]] = []
    for priority, key in enumerate(TEXT_KEYS):
        if key not in record:
            continue
        if "translated" in key.lower() or "translation" in key.lower():
            continue
        text = norm_text(record[key]).upper()
        toks = WORD_RE.findall(text)
        lexical = sum("-" in t or (t.isalpha() and len(t) <= 4) for t in toks)
        if toks:
            candidates.append((lexical, -priority, text))
    if not candidates:
        lower = {str(k).lower(): k for k in record}
        for priority, key in enumerate(TEXT_KEYS):
            original = lower.get(key.lower())
            if original is None:
                continue
            text = norm_text(record[original]).upper()
            toks = WORD_RE.findall(text)
            lexical = sum("-" in t or (t.isalpha() and len(t) <= 4) for t in toks)
            if toks:
                candidates.append((lexical, -priority, text))
    if not candidates:
        return ()
    text = max(candidates)[2]
    return tuple(WORD_RE.findall(text))

def load_records() -> tuple[list[Record], dict[str, Any]]:
    preferred = [
        ROOT / "corpus.json",
        ROOT / "data/corpus.json",
        ROOT / "data/lineara2-inscriptions/corpus.json",
        ROOT / "data/intake/public_source/inscriptions.json",
        ROOT / "data/intake/r617_candidate/inscriptions.json",
    ]
    json_paths = [p for p in preferred if p.exists()]
    json_paths.extend(
        p for p in ROOT.rglob("*.json")
        if p not in json_paths and p.stat().st_size < 80_000_000
        and not any(part in {"reports", ".git"} for part in p.parts)
    )
    scored: list[tuple[tuple[int, int, int], Path, str, list[tuple[str, dict[str, Any]]]]] = []
    parse_errors = []
    for path in json_paths:
        try:
            obj = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            parse_errors.append({"path": str(path.relative_to(ROOT)), "error": repr(exc)})
            continue
        for label, rows in candidate_record_sets(obj):
            n = len(rows)
            if not 500 <= n <= 5000:
                continue
            tokenised = sum(bool(tokens_from_record(rec)) for _, rec in rows)
            id_like = sum(bool(get_field(rec, ID_KEYS)) for _, rec in rows)
            target_bonus = 10_000 if 1500 <= n <= 2000 else 0
            scored.append(((target_bonus + tokenised, id_like, -abs(n - 1721)), path, label, rows))
    if not scored:
        raise RuntimeError("No corpus-like JSON record set found")
    score, path, label, rows = max(scored, key=lambda item: item[0])
    docs_raw = []
    ids = []
    for map_key, rec in rows:
        doc = get_field(rec, ID_KEYS) or map_key
        doc = re.sub(r"\s+", "", doc.upper())
        ids.append(doc)
        docs_raw.append((doc, rec, tokens_from_record(rec)))
    id_set = set(ids)

    def artifact_id(doc: str) -> str:
        # Merge a/b faces only where a sibling actually exists.
        m = re.match(r"^(.*?\d+)([AB])$", doc)
        if m and any(m.group(1) + face in id_set for face in ("A", "B") if m.group(1) + face != doc):
            return m.group(1)
        return doc

    records = []
    for doc, rec, tokens in docs_raw:
        if not tokens:
            continue
        site = get_field(rec, SITE_KEYS).upper() or re.match(r"^[A-Z]+", doc).group(0)
        support = get_field(rec, SUPPORT_KEYS).upper()
        records.append(Record(doc, artifact_id(doc), site, support, tokens))
    diagnostics = {
        "source_path": str(path.relative_to(ROOT)),
        "source_subtree": label,
        "raw_records": len(rows),
        "tokenised_records": len(records),
        "score": score,
        "parse_error_count": len(parse_errors),
    }
    if not 1500 <= len(rows) <= 2000 or len(records) < 1200:
        raise RuntimeError(f"Corpus guard failed: {diagnostics}")
    return records, diagnostics

def canonical_piece(piece: str) -> str:
    return piece.translate(str.maketrans("₂₃₄₅₆₇₈₉", "23456789"))

def split_word(token: str) -> tuple[str, ...] | None:
    if "+" in token or "-" not in token:
        return None
    pieces = tuple(canonical_piece(p) for p in token.split("-") if p)
    if len(pieces) < 2:
        return None
    if any(p in LOGOGRAMS for p in pieces):
        return None
    for p in pieces:
        if re.fullmatch(r"\*\d{3}", p):
            continue
        if not re.fullmatch(r"[A-Z]{1,3}[0-9]?", p):
            return None
    return pieces

def is_numeral(token: str) -> bool:
    if not token:
        return False
    if any(ch in FRACTIONS for ch in token):
        return True
    if re.fullmatch(r"\d+(?:[./]\d+)?", token):
        return True
    return bool(re.fullmatch(r"(?:NUM|FRAC)[A-Z0-9*+.-]*", token))

def build_occurrences(records: list[Record]) -> list[Occurrence]:
    out = []
    for rec in records:
        lexical_positions = [i for i, token in enumerate(rec.tokens) if split_word(token)]
        rank = {source_i: i for i, source_i in enumerate(lexical_positions)}
        for source_i in lexical_positions:
            token = rec.tokens[source_i]
            pieces = split_word(token)
            assert pieces is not None
            next_token = rec.tokens[source_i + 1] if source_i + 1 < len(rec.tokens) else ""
            out.append(Occurrence(
                token, pieces, rec.doc, rec.artifact, rec.site, rec.support,
                rank[source_i], len(lexical_positions), is_numeral(next_token),
            ))
    return out

def fisher_one_sided(a: int, b: int, c: int, d: int, direction: str = "greater") -> float:
    # Fixed-margin exact test, summing tables at least as extreme in the specified direction.
    row1, row2, col1 = a + b, c + d, a + c
    total = row1 + row2
    lo = max(0, row1 - (total - col1))
    hi = min(row1, col1)
    denom = math.comb(total, row1)
    def prob(x: int) -> float:
        return math.comb(col1, x) * math.comb(total - col1, row1 - x) / denom
    if direction == "greater":
        return min(1.0, sum(prob(x) for x in range(a, hi + 1)))
    return min(1.0, sum(prob(x) for x in range(lo, a + 1)))

def bh_adjust(rows: list[dict[str, Any]], key: str, out_key: str) -> None:
    indexed = sorted(enumerate(rows), key=lambda item: item[1][key])
    m = len(rows)
    running = 1.0
    values = [1.0] * m
    for reverse_rank, (original, row) in enumerate(reversed(indexed), 1):
        rank = m - reverse_rank + 1
        running = min(running, row[key] * m / rank)
        values[original] = min(1.0, running)
    for row, value in zip(rows, values):
        row[out_key] = value

def stable_fold(value: str, folds: int = 5) -> int:
    return int(hashlib.sha256(value.encode()).hexdigest()[:12], 16) % folds

def analyse(records: list[Record], occs: list[Occurrence]) -> dict[str, Any]:
    by_word: dict[str, list[Occurrence]] = defaultdict(list)
    for occ in occs:
        by_word[occ.word].append(occ)
    types = {word: instances[0].pieces for word, instances in by_word.items()}
    all_occ = list(occs)
    total_final = sum(o.final for o in all_occ)
    total_num = sum(o.next_is_numeral for o in all_occ)

    ending_types: dict[str, set[str]] = defaultdict(set)
    ending_occ: dict[str, list[Occurrence]] = defaultdict(list)
    ending_stems: dict[str, set[tuple[str, ...]]] = defaultdict(set)
    for word, pieces in types.items():
        ending = pieces[-1]
        stem = pieces[:-1]
        ending_types[ending].add(word)
        ending_stems[ending].add(stem)
        ending_occ[ending].extend(by_word[word])

    eligible = sorted(e for e, words in ending_types.items() if len(words) >= 4 and len(ending_stems[e]) >= 3)
    rows = []
    type_piece_set = set(types.values())
    for ending in eligible:
        words = ending_types[ending]
        inst = ending_occ[ending]
        stems = ending_stems[ending]
        bare_stems = {s for s in stems if s in type_piece_set}
        alternate_suffixes: dict[str, set[tuple[str, ...]]] = defaultdict(set)
        for stem in stems:
            for other in eligible:
                if other == ending:
                    continue
                if stem + (other,) in type_piece_set:
                    alternate_suffixes[other].add(stem)
        alternant_stems = set().union(*alternate_suffixes.values()) if alternate_suffixes else set()
        artifacts = {o.artifact for o in inst}
        sites = {o.site for o in inst}
        final = sum(o.final for o in inst)
        numbered = sum(o.next_is_numeral for o in inst)
        p_final = fisher_one_sided(final, len(inst) - final, total_final - final, len(all_occ) - len(inst) - (total_final - final), "greater")
        p_num_deplete = fisher_one_sided(numbered, len(inst) - numbered, total_num - numbered, len(all_occ) - len(inst) - (total_num - numbered), "less")
        rows.append({
            "ending": ending,
            "types": len(words),
            "occurrences": len(inst),
            "artifacts": len(artifacts),
            "sites": len(sites),
            "stems": len(stems),
            "bare_stems": len(bare_stems),
            "alternant_stems": len(alternant_stems),
            "alternate_suffixes": {k: len(v) for k, v in sorted(alternate_suffixes.items())},
            "final_count": final,
            "final_rate": final / len(inst),
            "numeral_followed": numbered,
            "numeral_rate": numbered / len(inst),
            "p_final": p_final,
            "p_num_deplete": p_num_deplete,
            "p_context_min": min(p_final, p_num_deplete),
            "words": sorted(words),
            "bare_examples": ["-".join(s) for s in sorted(bare_stems)],
            "alternant_examples": ["-".join(s) for s in sorted(alternant_stems)],
        })
    bh_adjust(rows, "p_final", "q_final")
    bh_adjust(rows, "p_num_deplete", "q_num_deplete")
    bh_adjust(rows, "p_context_min", "q_context_screen")

    # Global paradigm-network null. Keep word lengths and the observed
    # ending-frequency vector fixed; permute endings among type stems. The
    # sufficient-statistic implementation visits each assigned stem once.
    observed_edges = {}
    for row in rows:
        observed_edges[row["ending"]] = row["bare_stems"] + row["alternant_stems"]
    eligible_types = [pieces for pieces in types.values() if pieces[-1] in eligible]
    observed_endings = [pieces[-1] for pieces in eligible_types]
    stems = [pieces[:-1] for pieces in eligible_types]
    lengths = [len(pieces) for pieces in eligible_types]
    rng = random.Random(SEED)
    null_ge = Counter()
    bands: dict[int, list[int]] = defaultdict(list)
    for i, length in enumerate(lengths):
        bands[length].append(i)
    for _ in range(N_PERM):
        perm = list(observed_endings)
        for indexes in bands.values():
            vals = [perm[i] for i in indexes]
            rng.shuffle(vals)
            for i, value in zip(indexes, vals):
                perm[i] = value
        endings_at_stem: dict[tuple[str, ...], set[str]] = defaultdict(set)
        stems_at_ending: dict[str, set[tuple[str, ...]]] = defaultdict(set)
        for stem, ending in zip(stems, perm):
            endings_at_stem[stem].add(ending)
            stems_at_ending[ending].add(stem)
        for ending in eligible:
            score = 0
            for stem in stems_at_ending.get(ending, ()):
                score += int(stem in type_piece_set)
                score += int(bool(endings_at_stem[stem] - {ending}))
            if score >= observed_edges[ending]:
                null_ge[ending] += 1
    for row in rows:
        row["p_paradigm"] = (null_ge[row["ending"]] + 1) / (N_PERM + 1)
    bh_adjust(rows, "p_paradigm", "q_paradigm")

    # Five-fold nomination-held-out direction checks.  The inventory is
    # fixed globally, but each fold asks whether training-set contextual
    # direction repeats on unseen physical artifacts.
    for row in rows:
        ending = row["ending"]
        fold_checks = []
        for fold in range(5):
            train_target = [o for o in ending_occ[ending] if stable_fold(o.artifact) != fold]
            test_target = [o for o in ending_occ[ending] if stable_fold(o.artifact) == fold]
            train_bg = [o for o in all_occ if o.pieces[-1] != ending and stable_fold(o.artifact) != fold]
            test_bg = [o for o in all_occ if o.pieces[-1] != ending and stable_fold(o.artifact) == fold]
            if not test_target or not test_bg or not train_target or not train_bg:
                fold_checks.append({"fold": fold, "test_n": len(test_target), "evaluable": False})
                continue
            train_final_delta = sum(o.final for o in train_target) / len(train_target) - sum(o.final for o in train_bg) / len(train_bg)
            train_num_delta = sum(o.next_is_numeral for o in train_target) / len(train_target) - sum(o.next_is_numeral for o in train_bg) / len(train_bg)
            test_final_delta = sum(o.final for o in test_target) / len(test_target) - sum(o.final for o in test_bg) / len(test_bg)
            test_num_delta = sum(o.next_is_numeral for o in test_target) / len(test_target) - sum(o.next_is_numeral for o in test_bg) / len(test_bg)
            fold_checks.append({
                "fold": fold, "test_n": len(test_target), "evaluable": True,
                "final_direction_replicates": (train_final_delta == 0 or test_final_delta == 0 or train_final_delta * test_final_delta > 0),
                "numeral_direction_replicates": (train_num_delta == 0 or test_num_delta == 0 or train_num_delta * test_num_delta > 0),
                "train_final_delta": train_final_delta, "test_final_delta": test_final_delta,
                "train_numeral_delta": train_num_delta, "test_numeral_delta": test_num_delta,
            })
        evaluable = [f for f in fold_checks if f.get("evaluable")]
        row["folds_evaluable"] = len(evaluable)
        row["folds_final_replicated"] = sum(f.get("final_direction_replicates", False) for f in evaluable)
        row["folds_numeral_replicated"] = sum(f.get("numeral_direction_replicates", False) for f in evaluable)
        row["fold_checks"] = fold_checks

        row["promotion_gate"] = (
            row["q_paradigm"] < .05
            and row["alternant_stems"] + row["bare_stems"] >= 3
            and row["sites"] >= 2
            and (row["q_final"] < .05 or row["q_num_deplete"] < .05)
            and row["folds_evaluable"] >= 3
            and max(row["folds_final_replicated"], row["folds_numeral_replicated"]) >= row["folds_evaluable"] - 1
        )

    rows.sort(key=lambda r: (not r["promotion_gate"], r["q_paradigm"], r["q_context_screen"], -r["alternant_stems"], r["ending"]))
    return {
        "eligible_occurrences": len(all_occ),
        "eligible_types": len(types),
        "ending_inventory_tested": len(rows),
        "permutations": N_PERM,
        "rows": rows,
        "promotions": [r["ending"] for r in rows if r["promotion_gate"]],
    }

def render(payload: dict[str, Any], diagnostics: dict[str, Any]) -> str:
    rows = payload["rows"]
    fixed = {r["ending"]: r for r in rows if r["ending"] in {"TE", "JE", "TI"}}
    lines = [
        "ROUND r625 — EXHAUSTIVE SUFFIX-PARADIGM NETWORK",
        "=" * 78,
        "",
        "PURPOSE",
        "-" * 78,
        "Test every adequately represented final syllabogram for detachable,",
        "stem-preserving morphology under a length-conditioned permutation null,",
        "multiple-testing correction, physical-artifact clustering, and five-fold",
        "held-out context-direction checks. No gloss or language family is assumed.",
        "",
        "CORPUS AND GUARDS",
        "-" * 78,
        f"Corpus source: {diagnostics['source_path']} ({diagnostics['source_subtree']})",
        f"Raw records: {diagnostics['raw_records']:,}",
        f"Tokenised records: {diagnostics['tokenised_records']:,}",
        f"Eligible phonetic-word occurrences: {payload['eligible_occurrences']:,}",
        f"Eligible word types: {payload['eligible_types']:,}",
        f"Ending inventory tested: {payload['ending_inventory_tested']}",
        f"Length-conditioned permutations per ending: {payload['permutations']:,}",
        "Legacy translatedWords are never read; compounds/logograms, numerals, and",
        "malformed or damaged tokens are excluded. a/b faces are clustered only when",
        "a sibling face exists in the corpus.",
        "",
        "TOP COMPLETE-INVENTORY RESULTS",
        "-" * 78,
        "end  typ occ art site bare alt  p(par) q(par) q(final) q(num) held-out gate",
    ]
    for row in rows[:20]:
        held = f"{max(row['folds_final_replicated'], row['folds_numeral_replicated'])}/{row['folds_evaluable']}"
        lines.append(
            f"{row['ending']:<4} {row['types']:>3} {row['occurrences']:>3} {row['artifacts']:>3} "
            f"{row['sites']:>4} {row['bare_stems']:>4} {row['alternant_stems']:>3} "
            f"{row['p_paradigm']:.4g} {row['q_paradigm']:.4g} {row['q_final']:.4g} "
            f"{row['q_num_deplete']:.4g} {held:>8} {'PASS' if row['promotion_gate'] else '-'}"
        )
    lines += ["", "FIXED CANDIDATES", "-" * 78]
    for ending in ("TE", "JE", "TI"):
        row = fixed.get(ending)
        if not row:
            lines.append(f"-{ending}: not eligible under the pre-specified inventory gates.")
            continue
        lines += [
            f"-{ending}",
            f"  {row['types']} types / {row['occurrences']} occurrences / {row['artifacts']} artifacts / {row['sites']} sites",
            f"  bare-stem links: {row['bare_stems']}; other-ending links: {row['alternant_stems']}",
            f"  paradigm p={row['p_paradigm']:.8g}, BH q={row['q_paradigm']:.8g}",
            f"  final-position BH q={row['q_final']:.8g}; numeral-depletion BH q={row['q_num_deplete']:.8g}",
            f"  held-out directional replication: final {row['folds_final_replicated']}/{row['folds_evaluable']}; numeral {row['folds_numeral_replicated']}/{row['folds_evaluable']}",
            f"  promotion gate: {'PASS' if row['promotion_gate'] else 'FAIL'}",
            f"  bare examples: {', '.join(row['bare_examples'][:12]) or 'none'}",
            f"  alternant-stem examples: {', '.join(row['alternant_examples'][:12]) or 'none'}",
        ]
    lines += ["", "VERDICT", "-" * 78]
    promotions = payload["promotions"]
    if promotions:
        lines.append("Endings passing every conservative morphology/function gate: " + ", ".join("-" + x for x in promotions))
        lines.append("PASS means a FUNCTION-level morphological candidate only; it does not assign a case name, sound, gloss, or language affiliation.")
    else:
        lines.append("No new ending passes every conservative morphology/function gate.")
        lines.append("Any local paradigm remains a prioritised clue rather than a promoted function.")
    lines += [
        "",
        "INTERPRETIVE LIMITS",
        "-" * 78,
        "A stem-preserving edge is evidence of distributional segmentation, not proof",
        "that the visible base has one lexeme or that the ending has one meaning.",
        "Sparse inscriptions, uncertain boundaries, allography, homography, and genre",
        "mixture remain possible. Results must be re-run against the full RILA-S1",
        "edition before any lexical READ or named grammatical case is proposed.",
    ]
    return "\n".join(lines) + "\n"

def main() -> None:
    records, diagnostics = load_records()
    occurrences = build_occurrences(records)
    payload = analyse(records, occurrences)
    payload["corpus"] = diagnostics
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_TXT.write_text(render(payload, diagnostics), encoding="utf-8")
    cols = [
        "ending", "types", "occurrences", "artifacts", "sites", "stems",
        "bare_stems", "alternant_stems", "final_count", "final_rate",
        "numeral_followed", "numeral_rate", "p_paradigm", "q_paradigm",
        "p_final", "q_final", "p_num_deplete", "q_num_deplete",
        "folds_evaluable", "folds_final_replicated",
        "folds_numeral_replicated", "promotion_gate",
    ]
    with OUT_TSV.open("w", encoding="utf-8") as handle:
        handle.write("\t".join(cols) + "\n")
        for row in payload["rows"]:
            handle.write("\t".join(str(row[col]) for col in cols) + "\n")
    print(OUT_TXT.read_text(encoding="utf-8"))

if __name__ == "__main__":
    main()
