"""
R723 -- THE MORPHOLOGY NEGATIVES, POSITIVE-CONTROLLED (post hoc)
================================================================

Why. Two negatives about Linear A morphology were never run against a positive control, which R688's rule requires
before a negative can be cited:
  R625  "No new ending passes every conservative morphology/function gate" (54 endings tested);
  R627  "No candidate passes all held-out productivity gates" (100 prefixes and suffixes).
R626 re-runs R625's gate on subsets of the same corpus, so it cannot be more sensitive than R625 and inherits its
verdict. R628 tested 0 of 0 candidates (R688); no control can make it informative. R688 gave R627 only a
perfect-signal floor and did not touch R625.

Method. Both instruments are imported unchanged and run where suffix morphology is known to exist: Linear B, Mycenaean
Greek, an inflecting language written in the same syllabary and the same administrative genre.
  Data. The linearb.xyz inscription database (github.com/mwenge/linearb.xyz @ 84e0b00, LinearBInscriptions.js, 5,832
    inscriptions after JavaScript Map semantics for its duplicate keys), read from a local research copy at
    LINA_LINEARB_JS. No licence is stated, so the file is never committed; only counts, sign labels and statistics are
    written.
  Loader. R625's own record parser (tokens_from_record, get_field, and its a/b-face rule) on every inscription, so
    words, numerals and logograms are parsed exactly as for Linear A. Two changes, both to the transliterated words
    before parsing:
    - words that begin or end with a hyphen are dropped. That is linearb.xyz's mark for a word broken off (lineara.xyz
      has none), and R625's tokeniser would otherwise read "ko-no-" as a complete word KO-NO;
    - Linear B's unvalued signs with one or two digits (*56, *22, ...) are written with three (*056), as Linear A's
      are (*301). R625's tokeniser would otherwise cut "*56-ko-we" into a numeral 56 and a word KO-WE.
  Size. Linear B has about ten times Linear A's eligible word occurrences. Each of REPLICATES draws takes Linear B
    documents in a seeded random order until their eligible word occurrences reach Linear A's (1,305, R625's own
    count), and runs both instruments on that sample. The full Linear B corpus is also run once through R625.
  Fidelity. Both instruments, re-run on their own Linear A input, must reproduce their committed reports (every row's
    p, q and gate). The script stops if one does not.
Truth set. The suffixes that are Greek morphology appended to a complete word, fixed before any Linear B run:
    QE  -qe 'and' (te);  DE  allative and particle -de;  PI  instrumental -phi;  SI  dative and locative plural -si
    (also verbal third plural);  I  dative -i, -oi, -ai.
  Each class also holds some words whose final sign is part of the stem; the instruments see the class as a whole.
Verdict per instrument.
  POWERED if at least 80 % of the size-matched draws pass at least one truth-set suffix through the instrument's own
  gate, UNPOWERED otherwise. Passes of other endings are reported, not counted. An UNPOWERED negative says nothing
  about Linear A and is relabelled untested (R688).
Post hoc: designed after the negatives were published. The claim is about the instruments, not about Linear A.
REEVALUATION section 3.A had planned synthetic paradigms planted into Linear A. A real inflecting language at matched
size is the stronger control: whether a planted paradigm is found depends on the strength its planter chooses.
Standard library only; seeded, deterministic (draws run in parallel processes, each seeded by its index).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import random
import re
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LB_JS = Path(os.environ.get("LINA_LINEARB_JS", ROOT / "data" / "intake" / "local" / "linearb_xyz" /
                            "LinearBInscriptions.js"))
LB_COMMIT = "84e0b00ec00292e7afd4f88315dd715b11666efb"
OUT_DIR = ROOT / "reports" / "r723"
OUT_JSON = OUT_DIR / "morphology_positive_controls.json"
OUT_RESULTS = ROOT / "analysis" / "r723_morphology_positive_controls_results.txt"
SEED, REPLICATES, POWER_BAR = 723, 20, 0.80
WORKERS = int(os.environ.get("R723_WORKERS", "6"))
TRUTH = ("QE", "DE", "PI", "SI", "I")
INSTRUMENTS = {"r625": "analysis/r625_suffix_paradigm_network.py",
               "r627": "analysis/r627_heldout_affix_productivity.py"}
SHORT_SIGN = re.compile(r"\*(\d{1,2})(?!\d)")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_module(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


R627 = load_module("r723_r627", INSTRUMENTS["r627"])
R625 = R627.r625          # the module R627 itself imports, so both instruments share one parser


# --------------------------------------------------------------------------------------------------------- Linear B --
def clean_word(word):
    """None for a broken-off word; otherwise the word with short unvalued-sign numbers padded to three digits."""
    if not isinstance(word, str) or "-" not in word:
        return word
    if word.startswith("-") or word.endswith("-"):
        return None
    return SHORT_SIGN.sub(lambda m: "*" + m.group(1).zfill(3), word)


_LB_CACHE: dict = {}


def load_linear_b() -> tuple[list, dict]:
    if "records" in _LB_CACHE:
        return _LB_CACHE["records"], _LB_CACHE["meta"]
    tool = load_module("r723_js", "tools/lineara_js_to_json.py")
    source = LB_JS.read_bytes()
    duplicates: list = []
    inscriptions = tool.extract_map(source.decode("utf-8"), "inscriptions", duplicate_policy="last",
                                    duplicate_log=duplicates)
    rows, dropped, padded = [], 0, 0
    for key, rec in inscriptions.items():
        rec = dict(rec)
        kept = []
        for word in rec.get("transliteratedWords") or []:
            cleaned = clean_word(word)
            if cleaned is None:
                dropped += 1
                continue
            padded += cleaned != word
            kept.append(cleaned)
        rec["transliteratedWords"] = kept
        rows.append((key, rec))
    # R625.load_records, from the chosen record set on: ids, a/b faces, sites
    docs_raw, ids = [], []
    for map_key, rec in rows:
        doc = re.sub(r"\s+", "", (R625.get_field(rec, R625.ID_KEYS) or map_key).upper())
        ids.append(doc)
        docs_raw.append((doc, rec, R625.tokens_from_record(rec)))
    id_set = set(ids)

    def artifact_id(doc: str) -> str:
        m = re.match(r"^(.*?\d+)([AB])$", doc)
        if m and any(m.group(1) + face in id_set for face in ("A", "B") if m.group(1) + face != doc):
            return m.group(1)
        return doc

    records = []
    for doc, rec, tokens in docs_raw:
        if not tokens:
            continue
        site = R625.get_field(rec, R625.SITE_KEYS).upper() or re.match(r"^[A-Z]+", doc).group(0)
        support = R625.get_field(rec, R625.SUPPORT_KEYS).upper()
        records.append(R625.Record(doc, artifact_id(doc), site, support, tokens))
    meta = {"source": f"linearb.xyz @ {LB_COMMIT[:7]} LinearBInscriptions.js (local research copy, not committed)",
            "source_sha256": sha256_bytes(source), "inscriptions": len(inscriptions),
            "duplicate_keys_last_wins": len(duplicates), "broken_words_dropped": dropped,
            "two_digit_signs_padded": padded, "tokenised_records": len(records)}
    _LB_CACHE.update(records=records, meta=meta)
    return records, meta


def eligible_count(record) -> int:
    return sum(1 for token in record.tokens if R625.split_word(token))


def size_matched_sample(records: list, target: int, replicate: int) -> list:
    order = list(range(len(records)))
    random.Random(SEED * 1000 + replicate).shuffle(order)
    sample, total = [], 0
    for i in order:
        if total >= target:
            break
        n = eligible_count(records[i])
        if n == 0:
            continue
        sample.append(records[i])
        total += n
    return sample


# ---------------------------------------------------------------------------------------------------- instruments --
R625_FIELDS = ("types", "occurrences", "sites", "bare_stems", "alternant_stems", "p_paradigm", "q_paradigm", "q_final",
               "q_num_deplete", "folds_evaluable", "folds_final_replicated", "folds_numeral_replicated",
               "promotion_gate")
R627_FIELDS = ("types", "fold_trials", "fold_successes", "success_folds", "success_sites", "site_successes",
               "p_productivity", "q_productivity", "productivity_gate")


def run_r625(records: list) -> dict:
    occurrences = R625.build_occurrences(records)
    payload = R625.analyse(records, occurrences)
    rows = {r["ending"]: r for r in payload["rows"]}
    return {
        "eligible_occurrences": payload["eligible_occurrences"], "eligible_types": payload["eligible_types"],
        "endings_tested": payload["ending_inventory_tested"], "promotions": list(payload["promotions"]),
        "truth": {e: ({k: rows[e][k] for k in R625_FIELDS} if e in rows else None) for e in TRUTH},
    }


def run_r627(records: list) -> dict:
    result = R627.analyse(records)
    rows = {(r["orientation"], r["affix"]): r for r in result["rows"]}
    return {
        "eligible_occurrences": result["eligible_occurrences"], "eligible_types": result["eligible_types"],
        "tests": result["tests"], "productive": list(result["productive_affixes"]),
        "truth": {e: ({k: rows[("suffix", e)][k] for k in R627_FIELDS} if ("suffix", e) in rows else None)
                  for e in TRUTH},
    }


def describe(records: list) -> dict:
    occs = R625.build_occurrences(records)
    return {"documents": len(records), "eligible_occurrences": len(occs),
            "eligible_types": len({o.pieces for o in occs}), "artifacts": len({o.artifact for o in occs}),
            "sites": len({o.site for o in occs})}


def replicate_job(args: tuple) -> dict:
    replicate, target = args
    records, _ = load_linear_b()
    sample = size_matched_sample(records, target, replicate)
    started = time.monotonic()
    out = {"replicate": replicate, "sample": describe(sample), "r625": run_r625(sample), "r627": run_r627(sample)}
    print(f"  draw {replicate}: {time.monotonic() - started:.0f} s", flush=True)
    return out


def full_r625_job(_: int) -> dict:
    records, _ = load_linear_b()
    started = time.monotonic()
    out = {"sample": describe(records), "r625": run_r625(records)}
    print(f"  full corpus (R625): {time.monotonic() - started:.0f} s", flush=True)
    return out


# ------------------------------------------------------------------------------------------------------- fidelity --
def fidelity() -> dict:
    records, diagnostics = R625.load_records()
    committed625 = json.loads((ROOT / "reports/r625/suffix_paradigm_network.json").read_text(encoding="utf-8"))
    committed627 = json.loads((ROOT / "reports/r627/heldout_affix_productivity.json").read_text(encoding="utf-8"))
    rerun625 = R625.analyse(records, R625.build_occurrences(records))
    rerun627 = R627.analyse(records)

    def key625(rows):
        return [(r["ending"], r["p_paradigm"], r["q_paradigm"], r["q_final"], r["q_num_deplete"], r["promotion_gate"])
                for r in rows]

    def key627(rows):
        return [(r["orientation"], r["affix"], r["fold_trials"], r["fold_successes"], r["p_productivity"],
                 r["q_productivity"], r["productivity_gate"]) for r in rows]

    return {"corpus": diagnostics["source_path"].replace("\\", "/"), "linear_a": describe(records),
            "r625_rows": len(rerun625["rows"]), "r625_reproduced": key625(rerun625["rows"]) == key625(committed625["rows"]),
            "r625_promotions": list(rerun625["promotions"]),
            "r625_eligible_occurrences": rerun625["eligible_occurrences"],
            "r627_rows": len(rerun627["rows"]), "r627_reproduced": key627(rerun627["rows"]) == key627(committed627["rows"]),
            "r627_productive": list(rerun627["productive_affixes"])}


# -------------------------------------------------------------------------------------------------------- verdict --
def summarise(draws: list[dict]) -> dict:
    out = {}
    for inst, passed_key in (("r625", "promotions"), ("r627", "productive")):
        truth_hits, any_hits, per_label = 0, 0, Counter()
        for d in draws:
            passed = d[inst][passed_key]
            suffixes = [p.split(":", 1)[1] for p in passed if p.startswith("suffix:")] if inst == "r627" else passed
            per_label.update(passed)
            any_hits += bool(passed)
            truth_hits += any(label in TRUTH for label in suffixes)
        power = truth_hits / len(draws)
        out[inst] = {"draws": len(draws), "draws_passing_a_truth_suffix": truth_hits,
                     "draws_passing_anything": any_hits, "power_truth": power, "power_any": any_hits / len(draws),
                     "pass_frequency": dict(sorted(per_label.items(), key=lambda kv: (-kv[1], kv[0]))),
                     "verdict": "POWERED" if power >= POWER_BAR else "UNPOWERED"}
    return out


def median(xs: list) -> float:
    xs = sorted(xs)
    return xs[len(xs) // 2] if xs else float("nan")


def render(report: dict) -> str:
    f, s = report["fidelity"], report["summary"]
    lb, full = report["linear_b"], report.get("full_corpus_r625")
    lines = [
        "R723 -- THE MORPHOLOGY NEGATIVES, POSITIVE-CONTROLLED (post hoc)", "=" * 78, "",
        "CLAIM CEILING: this round is about the instruments R625 and R627, not about Linear A. It names no",
        "morpheme, case, value or affiliation.", "",
        "0. FIDELITY (both instruments re-run on their own Linear A input)",
        f"  corpus {f['corpus']}: {f['linear_a']['documents']:,} documents with a word, "
        f"{f['linear_a']['eligible_occurrences']:,} eligible occurrences, {f['linear_a']['eligible_types']:,} types, "
        f"{f['linear_a']['artifacts']:,} artifacts, {f['linear_a']['sites']} sites",
        f"  R625: {f['r625_rows']} endings, committed report reproduced: {f['r625_reproduced']}; "
        f"promotions: {', '.join(f['r625_promotions']) or 'none'}",
        f"  R627: {f['r627_rows']} affixes, committed report reproduced: {f['r627_reproduced']}; "
        f"passes: {', '.join(f['r627_productive']) or 'none'}", "",
        "1. LINEAR B INPUT",
        f"  {lb['source']}",
        f"  sha256 {lb['source_sha256']}",
        f"  {lb['inscriptions']:,} inscriptions ({lb['duplicate_keys_last_wins']} duplicate keys, last wins); "
        f"{lb['broken_words_dropped']:,} broken words dropped;",
        f"  {lb['two_digit_signs_padded']} words with a short unvalued-sign number padded; "
        f"{lb['tokenised_records']:,} tokenised records",
        f"  size target: Linear A's {report['target_eligible_occurrences']:,} eligible word occurrences; "
        f"{report['replicates']} draws", "",
        "  draw  docs  occ  types artifacts sites | R625 promotions            | R627 passes",
    ]
    for d in report["draws"]:
        smp = d["sample"]
        p625 = ",".join(d["r625"]["promotions"]) or "-"
        p627 = ",".join(d["r627"]["productive"]) or "-"
        lines.append(f"  {d['replicate']:>4} {smp['documents']:>5} {smp['eligible_occurrences']:>4} "
                     f"{smp['eligible_types']:>6} {smp['artifacts']:>9} {smp['sites']:>5} | {p625:<26} | {p627}")
    lines += ["", "2. POWER AT LINEAR A'S SIZE (truth set: " + ", ".join(TRUTH) + ")"]
    for inst, label in (("r625", "R625 promotion gate"), ("r627", "R627 productivity gate")):
        v = s[inst]
        lines.append(f"  {label}: a truth-set suffix passes in {v['draws_passing_a_truth_suffix']}/{v['draws']} draws "
                     f"(power {v['power_truth']:.2f}); anything passes in {v['draws_passing_anything']}/{v['draws']}")
        freq = ", ".join(f"{k} {n}" for k, n in v["pass_frequency"].items()) or "none"
        lines.append(f"    passes by label: {freq}")
    lines += ["", "3. TRUTH-SET SUFFIXES IN THE DRAWS (medians over the draws that test them; gate = passes)"]
    for e in TRUTH:
        a = [d["r625"]["truth"][e] for d in report["draws"] if d["r625"]["truth"][e]]
        b = [d["r627"]["truth"][e] for d in report["draws"] if d["r627"]["truth"][e]]
        lines.append(f"  -{e:<3} R625 tested in {len(a):>2}: types {median([r['types'] for r in a])}, "
                     f"q(paradigm) {median([r['q_paradigm'] for r in a]):.3g}, q(final) "
                     f"{median([r['q_final'] for r in a]):.3g}, q(numeral) "
                     f"{median([r['q_num_deplete'] for r in a]):.3g}, gate {sum(r['promotion_gate'] for r in a)}")
        lines.append(f"       R627 tested in {len(b):>2}: held-out successes "
                     f"{median([r['fold_successes'] for r in b])}/{median([r['fold_trials'] for r in b])}, "
                     f"q {median([r['q_productivity'] for r in b]):.3g}, gate {sum(r['productivity_gate'] for r in b)}")
    if full:
        fr = full["r625"]
        lines += ["", "4. THE FULL LINEAR B CORPUS THROUGH R625 (about ten times Linear A's size)",
                  f"  {full['sample']['eligible_occurrences']:,} occurrences, {full['sample']['eligible_types']:,} "
                  f"types, {full['sample']['sites']} sites; {fr['endings_tested']} endings tested; promotions: "
                  f"{', '.join(fr['promotions']) or 'none'}"]
        for e in TRUTH:
            t = fr["truth"][e]
            if t:
                lines.append(f"    -{e:<3} types {t['types']}, q(paradigm) {t['q_paradigm']:.3g}, q(final) "
                             f"{t['q_final']:.3g}, q(numeral) {t['q_num_deplete']:.3g}, gate {t['promotion_gate']}")
    lines += ["", "VERDICT",
              f"  R625: {s['r625']['verdict']} (power {s['r625']['power_truth']:.2f}; bar {POWER_BAR})",
              f"  R627: {s['r627']['verdict']} (power {s['r627']['power_truth']:.2f}; bar {POWER_BAR})",
              "  R626 inherits R625's verdict; R628 tested 0 of 0 (R688)."]
    for inst, neg in (("r625", "R625/R626 'no ending passes every morphology/function gate'"),
                      ("r627", "R627 'no affix passes the held-out productivity gates'")):
        if s[inst]["verdict"] == "UNPOWERED":
            lines.append(f"  {neg} -> UNTESTED: the gate misses Greek suffixes at Linear A's size.")
        else:
            lines.append(f"  {neg} -> stands as tested: the gate finds Greek suffixes at Linear A's size.")
    return "\n".join(lines) + "\n"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    started = time.monotonic()
    if not LB_JS.exists():
        raise SystemExit(f"Linear B source not found: {LB_JS} (set LINA_LINEARB_JS)")
    fid = fidelity()
    print(f"fidelity: {fid} ({time.monotonic() - started:.0f} s)", flush=True)
    if not (fid["r625_reproduced"] and fid["r627_reproduced"]):
        raise SystemExit("FIDELITY FAIL")
    _, meta = load_linear_b()
    target = fid["r625_eligible_occurrences"]
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        full_future = pool.submit(full_r625_job, 0)
        draws = list(pool.map(replicate_job, [(i, target) for i in range(REPLICATES)]))
        full = full_future.result()
    report = {
        "round": "R723", "post_hoc": True, "seed": SEED, "replicates": REPLICATES, "power_bar": POWER_BAR,
        "truth_set": list(TRUTH), "target_eligible_occurrences": target,
        "instrument_sha256_lf": {rel: sha256_bytes((ROOT / rel).read_bytes().replace(b"\r\n", b"\n"))
                                 for rel in INSTRUMENTS.values()},
        "fidelity": fid, "linear_b": meta, "draws": draws, "full_corpus_r625": full,
        "summary": summarise(draws),
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    text = render(report)
    OUT_RESULTS.write_text(text, encoding="utf-8", newline="\n")
    print(text)
    print(f"({time.monotonic() - started:.0f} s)")


if __name__ == "__main__":
    main()
