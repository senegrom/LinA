"""Re-score stored readings (results/reader_eval_<tag>.json) against the frozen baseline and against R710's current
corpus (data/corpus_current/linear_a_current.json), without re-running any model. The current corpus writes into the
transliteration the damage that the baseline records only in the glyph field, merges the words that R709's collation
joined, and so on (R710); scoring.gold_tokens keeps a damaged word's legible signs as gold signs but does not ask for
the damaged word to be read exactly.
Usage: rescore.py [TAG ...]   (default: every reader_eval_*.json in <WORK>/results). Writes reader_eval_<tag>.rescored.json.
"""
import json
import sys
from collections import defaultdict

import scoring as sc
from config import REPO, WORK

CORPORA = {"baseline": REPO / "data" / "lineara.xyz" / "inscriptions.json",
           "current": REPO / "data" / "corpus_current" / "linear_a_current.json"}


def rescore(ev: dict, data: dict) -> dict:
    docs = ev["held_out_docs"]
    gold = {d: sc.gold_tokens(d, data) for d in docs}
    rows, chance = defaultdict(lambda: defaultdict(list)), defaultdict(lambda: defaultdict(list))
    for key, lines in ev["readings"].items():
        mode, name = key.split("/", 1)
        doc, suffix = name.rsplit("-", 1)
        kind = "photo" if suffix == "Inscription" else "drawing"
        pred = sc.pred_tokens(lines)
        rows[mode][kind].append(sc.score(gold[doc], pred))
        for other in docs:
            if other != doc:
                chance[mode][kind].append(sc.score(gold[other], pred))
    return {m: {k: {"reader": sc.pooled(rows[m][k]), "chance": sc.pooled(chance[m][k])} for k in rows[m]} for m in rows}


def main():
    tags = sys.argv[1:] or [p.stem[len("reader_eval_"):] for p in sorted((WORK / "results").glob("reader_eval_*.json"))
                            if not p.stem.endswith(".rescored") and "pre_wb" not in p.stem]
    data = {name: json.loads(path.read_text(encoding="utf-8")) for name, path in CORPORA.items()}
    for tag in tags:
        ev = json.loads((WORK / "results" / f"reader_eval_{tag}.json").read_text(encoding="utf-8"))
        out = {name: rescore(ev, d) for name, d in data.items()}
        (WORK / "results" / f"reader_eval_{tag}.rescored.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
        print(f"== {tag}")
        for mode in out["baseline"]:
            for kind in ("photo", "drawing"):
                a, b = out["baseline"][mode][kind]["reader"], out["current"][mode][kind]["reader"]
                print(f"  {mode:<16} {kind:<7} signs {a['sign_recall']:.3f} -> {b['sign_recall']:.3f}  precision "
                      f"{a['sign_precision']:.3f} -> {b['sign_precision']:.3f}  words {a['word_recall']:.3f} -> "
                      f"{b['word_recall']:.3f}  numerals {a['numeral_recall']:.3f} -> {b['numeral_recall']:.3f}  "
                      f"(gold signs {a['gold_signs']} -> {b['gold_signs']})")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
