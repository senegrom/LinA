"""
R694 -- IS THERE A WORD-FINAL MARKER CLASS ONCE THE OPERATOR WORDS ARE REMOVED?
==============================================================================

R692 Q3 found three word-final-restricted Linear A signs (>= 80% of >= 5
occurrences word-final): *118, RA2 and RO. RO's finality is the operator
vocabulary (KU-RO, KI-RO, SA-RO, PO-TO-KU-RO), *118's is the terminal-stem
behaviour of R663. This round asks the question the R692 lead actually poses:
after removing the administrative operator words, does ANY closed set of
word-final-restricted signs remain that could be a grammatical marker class?

Design. Remove the operator/heading words (the R518/R519 operator set plus the
dialogue-generator exclusion list: KU-RO, KI-RO, PO-TO-KU-RO, SA-RA2, A-DU,
SA-RO, KA-PA, KI-RA) from the R692 word-type set; recompute final- and
initial-restricted signs with the within-word shuffle null (2,000 shuffles);
for each remaining final-restricted sign list the word types it closes and the
number of distinct stems (word minus final sign). A marker class must attach
to several stems; a sign that closes one or two words is lexicon.

Verdict rule (mechanical):
  MARKER_CLASS_CANDIDATE  if >= 2 final-restricted signs remain, the set is
                          above the shuffle null at p < 0.01, and each such sign
                          closes >= 3 distinct stems;
  NO_MARKER_CLASS         otherwise (the R692 Q3 signal is lexicon/orthography).

Claim ceiling. Positional restriction only; no value, function, or reading is
assigned to any sign. Standard library only; deterministic.
"""
from __future__ import annotations

import collections
import importlib.util
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("r692", ROOT / "analysis" / "r692_language_typology_probes.py")
r692 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r692)

OUT_DIR = ROOT / "reports" / "r694"
OUT_JSON = OUT_DIR / "final_restricted_marker_class.json"
OUT_RESULTS = ROOT / "analysis" / "r694_final_restricted_marker_class_results.txt"
SEED = 69420260902
OPERATORS = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA₂", "SA-RA2", "A-DU", "SA-RO", "KA-PA", "KI-RA"}

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line)


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R694 -- WORD-FINAL MARKER CLASS AFTER REMOVING THE OPERATOR WORDS?")
    w("=" * 78)
    w()
    w("CLAIM CEILING: positional restriction only; no value, function, or reading.")
    w(f"Seed={SEED}; within-word shuffles={r692.N_PERM_SHUFFLE}; stdlib only.")
    w()
    records = r692.load_la_layout()
    types_all = sorted({t for rec in records for t in rec["words"]})
    kept = [t for t in types_all if t.translate(r692.SUBS) not in {o.translate(r692.SUBS) for o in OPERATORS}]
    removed = sorted(set(types_all) - set(kept))
    w(f"CENSUS: word types={len(types_all)}; operator/heading types removed={len(removed)} {removed}; kept={len(kept)}")
    words = [r692.signs_of(t) for t in kept]
    sh = r692.shuffle_probes(words, random.Random(SEED), "Linear A minus operators")
    fr, ir = sh["final_restricted"], sh["initial_restricted"]
    w()
    w("POSITION-RESTRICTED SIGNS (>= 5 occurrences in words of >= 2 signs; >= 80% at the position)")
    w(f"  final-restricted   {fr['observed']} (null {fr['null_mean']:.2f}, p={fr['p_greater']:.4f}) = {sh['final_restricted_signs']}")
    w(f"  initial-restricted {ir['observed']} (null {ir['null_mean']:.2f}, p={ir['p_greater']:.4f}) = {sh['initial_restricted_signs']}")
    w()
    detail = {}
    for sign in sh["final_restricted_signs"]:
        closers = sorted(t for t in kept if r692.signs_of(t)[-1] == sign and len(r692.signs_of(t)) >= 2)
        stems = {"-".join(r692.signs_of(t)[:-1]) for t in closers}
        occ = sum(1 for s in words if sign in s)
        fin = sum(1 for s in words if len(s) >= 2 and s[-1] == sign)
        detail[sign] = {"word_types_closed": closers, "distinct_stems": len(stems), "occurrences": occ, "final_occurrences": fin}
        w(f"  {sign}: closes {len(closers)} word types on {len(stems)} distinct stems; {fin}/{occ} occurrences final; types: {', '.join(closers[:14])}{' ...' if len(closers) > 14 else ''}")
    w()
    qualifying = [s for s, d in detail.items() if d["distinct_stems"] >= 3]
    candidate = len(sh["final_restricted_signs"]) >= 2 and fr["p_greater"] < 0.01 and len(qualifying) == len(sh["final_restricted_signs"]) and len(qualifying) >= 2
    verdict = "MARKER_CLASS_CANDIDATE" if candidate else "NO_MARKER_CLASS"
    w("VERDICT")
    w(f"  {verdict}")
    w(f"  rule: >=2 final-restricted signs [{len(sh['final_restricted_signs'])}], set p<0.01 [{fr['p_greater']:.4f}], each on >=3 stems [{qualifying}]")
    w("  NO_MARKER_CLASS means the R692 Q3 signal is lexicon (operator words, a terminal stem) and orthography,")
    w("  not a grammatical ending class. No value or function is assigned to any sign.")
    w()
    hashes = {"corpus": r692.r687.sha256(r692.CORPUS)}
    w("INPUT HASHES")
    w(f"  corpus: {hashes['corpus']}")
    w()
    w("Outputs:")
    w(f"  {OUT_JSON.relative_to(ROOT).as_posix()}")
    result = {"round": "r694", "seed": SEED, "operators_removed": removed, "kept_types": len(kept),
              "final_restricted": fr, "initial_restricted": ir, "final_restricted_signs": sh["final_restricted_signs"],
              "initial_restricted_signs": sh["initial_restricted_signs"], "detail": detail, "verdict": verdict,
              "input_hashes": hashes}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
