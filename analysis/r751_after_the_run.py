"""
R751, AFTER THE RUN (post hoc, no weight beside the registered result): THE FIVE NAMES OF THE ACCOUNTS
======================================================================================================

Why. PAPER.md says that five words of the accounts are written exactly like names in Linear B (R750), and compared them
with R696's made-up words, which give 0.2. R751 counts otherwise: the signs of the tested words dealt anew among them,
place by place, times RATIO, the factor by which real words of other languages meet more words of Linear B than their
own signs would. This script puts the five to that count, so that the paper can say what Linear A's own common syllables
would give. RATIO was measured on all words of Linear B, not on its names. No label is issued.

Usage: r751_after_the_run.py    (standard library only; needs R751's report; a few seconds)
"""
from __future__ import annotations

import collections
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "reports" / "r751" / "words_in_both_scripts.json"
OUT_JSON = ROOT / "reports" / "r751" / "after_the_run.json"
OUT_RESULTS = ROOT / "analysis" / "r751_after_the_run_results.txt"


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def against(words: list, target: set, times: float, r751) -> dict:
    """The words that stand in `target`, and what their own signs would give, as such and times RATIO."""
    sizes, own = dict(collections.Counter(len(t.split("-")) for t in words)), r751.dealt(words, sorted(target))
    found = sorted(set(words) & target)
    return {"found": found, "own_signs_give": round(sum(own.values()), 2),
            "times_ratio": round(times * sum(own.values()), 2),
            "p": round(r751.surplus(len(found), sizes, own, times)["p"], 4)}


def build() -> dict:
    r751 = _load("r751_for_after", "analysis/r751_words_in_both_scripts.py")
    r750 = _load("r750_for_r751", "analysis/r750_short_paper_numbers.py")
    r692 = _load("r696_for_r751", "analysis/r696_onomastic_stem_equations.py").r692
    times = json.loads(RUN.read_text(encoding="utf-8"))["ratio"]["whole"]
    entries = {t for rec in r750.with_rule(r692, "CORPUS", r751.CURRENT, r692.load_la_layout) for t in rec["entries"]}
    words = r751.tested(entries)
    lists = [r750.linear_b("name_slots", [x]) & set(r751.linear_b()) for x in ("lb", "lb2")]
    return {"round": "r751", "post_hoc": True, "words_of_the_accounts": len(words), "ratio": times,
            "names_of_either_list": against(words, lists[0] | lists[1], times, r751),
            "names_of_both_lists": against(words, lists[0] & lists[1], times, r751)}


def results_lines(d: dict) -> list:
    out = ["R751, AFTER THE RUN (post hoc): THE FIVE NAMES OF THE ACCOUNTS",
           f"{d['words_of_the_accounts']} words of the accounts of three or four plain syllables; RATIO {d['ratio']}"]
    for key in ("names_of_either_list", "names_of_both_lists"):
        r = d[key]
        out.append(f"   {key.replace('_', ' ')}: {len(r['found'])} ({', '.join(r['found'])}); their own signs give "
                   f"{r['own_signs_give']}, times RATIO {r['times_ratio']}, p {r['p']}")
    return out


def main() -> dict:
    d = build()
    OUT_JSON.write_bytes((json.dumps(d, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    text = "\n".join(results_lines(d)) + "\n"
    OUT_RESULTS.write_bytes(text.encode("utf-8"))
    print(text)
    return d


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
