"""
R698 -- ORTHOGRAPHIC OR MORPHOLOGICAL? DOCUMENT- AND SCRIBE-CONDITIONED VARIATION
==================================================================================

R687 showed word-final vowel alternation at Linear B's rate; R690 found no
preferred vowel oppositions; R692 Q6 found none of Linear B's suffixal
predictability. What remained undecidable was whether the alternants
(KI-RO / KI-RA / KI-RU, A-DA / A-DE / A-DU, JA-SA-SA-RA-ME / -MA ...) are
spelling variants of one word or contrasting forms. The corpus carries the
metadata to ask: two spellings of ONE word should be distributed across
scribes and documents (a scribe writes a word one way), whereas contrasting
forms can stand side by side on one tablet.

Design. Take the word-final minimal pairs of R687 in three classes: vowel
alternants (same consonant, different vowel), other final pairs, and non-final
pairs. For each pair record whether the two words (a) co-occur on at least one
document, (b) are written by at least one common scribe on different
documents, (c) share a site. Null: frequency-matched random word pairs (each
member drawn from the same token-frequency bin as the corresponding alternant;
10,000 replicate pair sets) -> expected co-occurrence rates.
Statistics: same-document rate (primary) and same-scribe rate (secondary) vs
the null distribution, per class.

Verdict rule (mechanical; vowel-alternant class, needs >= 20 pairs):
  CONTRASTIVE_FORMS       if same-document rate > null 99th percentile;
  ORTHOGRAPHIC_LEANING    if same-document rate < null 1st percentile;
  INDETERMINATE           otherwise; UNDERPOWERED if < 20 pairs.

Claim ceiling. A contrast between two forms on one document says they are not
free spellings of one word; it does not say what the contrast means, assigns
no value or function, and names no grammatical category. Standard library
only; deterministic.
"""
from __future__ import annotations

import collections
import importlib.util
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("r687", ROOT / "analysis" / "r687_grid_consistency_minimal_pairs.py")
r687 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r687)

OUT_DIR = ROOT / "reports" / "r698"
OUT_JSON = OUT_DIR / "document_conditioned_variation.json"
OUT_PAIRS = OUT_DIR / "alternant_attestations.tsv"
OUT_RESULTS = ROOT / "analysis" / "r698_document_conditioned_variation_results.txt"
SEED = 69820260905
N_REP = 10000

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line)


def attestations():
    """word -> {'docs': set, 'scribes': set, 'sites': set, 'tokens': int} over undamaged syllabic tokens."""
    data = json.loads(r687.CORPUS.read_text(encoding="utf-8"))
    att = collections.defaultdict(lambda: {"docs": set(), "scribes": set(), "sites": set(), "tokens": 0})
    for key, rec in data.items():
        tw = rec.get("transliteratedWords") or []
        gw = rec.get("words") or []
        if len(tw) != len(gw):
            continue
        for t, g in zip(tw, gw):
            if "-" not in t or r687.LACUNA in g or any(c in t for c in "[]?+"):
                continue
            if not all(s and r687.LA_SIGN_RE.fullmatch(s) for s in t.split("-")):
                continue
            a = att[t]
            a["docs"].add(key)
            if rec.get("scribe"):
                a["scribes"].add(rec["scribe"])
            a["sites"].add(rec.get("site", ""))
            a["tokens"] += 1
    return att


def freq_bin(n):
    return 1 if n == 1 else (2 if n == 2 else (3 if n <= 5 else 4))


def rates(pairs, att):
    doc = scr = site = 0
    n_scr = 0
    for a, b in pairs:
        A, B = att[a], att[b]
        doc += bool(A["docs"] & B["docs"])
        if A["scribes"] and B["scribes"]:
            n_scr += 1
            scr += bool((A["scribes"] & B["scribes"]) and not (A["docs"] & B["docs"]))
        site += bool(A["sites"] & B["sites"])
    n = len(pairs)
    return {"n": n, "same_document": doc / n if n else None, "same_scribe_other_document": (scr / n_scr) if n_scr else None,
            "n_with_scribes": n_scr, "same_site": site / n if n else None}


def null_rates(pairs, att, by_bin, rng):
    docs, scrs = [], []
    for _ in range(N_REP):
        sample = []
        for a, b in pairs:
            x = rng.choice(by_bin[freq_bin(att[a]["tokens"])])
            y = rng.choice(by_bin[freq_bin(att[b]["tokens"])])
            while y == x:
                y = rng.choice(by_bin[freq_bin(att[b]["tokens"])])
            sample.append((x, y))
        r = rates(sample, att)
        docs.append(r["same_document"])
        if r["same_scribe_other_document"] is not None:
            scrs.append(r["same_scribe_other_document"])
    docs.sort()
    scrs.sort()

    def pct(arr, q):
        return arr[min(len(arr) - 1, int(q * len(arr)))] if arr else None

    return {"same_document_mean": sum(docs) / len(docs), "same_document_p01": pct(docs, 0.01), "same_document_p99": pct(docs, 0.99),
            "same_scribe_mean": (sum(scrs) / len(scrs)) if scrs else None, "same_scribe_p01": pct(scrs, 0.01), "same_scribe_p99": pct(scrs, 0.99),
            "_docs": docs}


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R698 -- ORTHOGRAPHIC OR MORPHOLOGICAL? DOCUMENT- AND SCRIBE-CONDITIONED VARIATION")
    w("=" * 78)
    w()
    w("CLAIM CEILING: whether alternants are free spellings of one word or contrasting forms; no meaning,")
    w("value, function, or grammatical category is assigned.")
    w(f"Seed={SEED}; replicate pair sets={N_REP}; stdlib only.")
    w()
    att = attestations()
    _, la_counts, _ = r687.load_la()
    pairs_all = r687.minimal_pairs(la_counts)
    values = r687.plain_values(sorted({s for t in la_counts for s in t.split("-")}), r687.LA_PLAIN_RE)
    classes = {"vowel_alternant_final": [], "other_final": [], "non_final": []}
    for ta, tb, L, pos, x, y in pairs_all:
        if ta not in att or tb not in att:
            continue
        if pos == L - 1:
            vx, vy = values.get(x), values.get(y)
            if vx and vy and vx[0] == vy[0] and vx[1] != vy[1]:
                classes["vowel_alternant_final"].append((ta, tb))
            else:
                classes["other_final"].append((ta, tb))
        else:
            classes["non_final"].append((ta, tb))
    by_bin = collections.defaultdict(list)
    for t, a in att.items():
        by_bin[freq_bin(a["tokens"])].append(t)
    w("CENSUS: " + "; ".join(f"{k}={len(v)} pairs" for k, v in classes.items()) + f"; words with scribe data={sum(1 for a in att.values() if a['scribes'])}/{len(att)}")
    w()
    results = {}
    rng = random.Random(SEED)
    for name, pairs in classes.items():
        obs = rates(pairs, att)
        nul = null_rates(pairs, att, by_bin, rng)
        docs = nul.pop("_docs")
        p_hi = (sum(1 for d in docs if d >= obs["same_document"]) + 1) / (N_REP + 1)
        p_lo = (sum(1 for d in docs if d <= obs["same_document"]) + 1) / (N_REP + 1)
        results[name] = {"observed": obs, "null": nul, "p_same_document_greater": p_hi, "p_same_document_less": p_lo}
        w(f"{name}: pairs={obs['n']}")
        w(f"  same document: observed {obs['same_document']:.3f} vs null mean {nul['same_document_mean']:.3f} [1%..99%: {nul['same_document_p01']:.3f}..{nul['same_document_p99']:.3f}]  p_greater={p_hi:.4f} p_less={p_lo:.4f}")
        if obs["same_scribe_other_document"] is not None:
            w(f"  same scribe, other document: observed {obs['same_scribe_other_document']:.3f} (pairs with scribes {obs['n_with_scribes']}) vs null mean {nul['same_scribe_mean']:.3f}")
        w(f"  same site: observed {obs['same_site']:.3f}")
        w()
    va = classes["vowel_alternant_final"]
    with OUT_PAIRS.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("word_a\tword_b\tdocs_a\tdocs_b\tshared_docs\tshared_scribes\tshared_sites\n")
        for a, b in sorted(va):
            A, B = att[a], att[b]
            fh.write(f"{a}\t{b}\t{len(A['docs'])}\t{len(B['docs'])}\t{' '.join(sorted(A['docs'] & B['docs']))}\t{' '.join(sorted(A['scribes'] & B['scribes']))}\t{' '.join(sorted(A['sites'] & B['sites']))}\n")
    shared = [(a, b, sorted(att[a]["docs"] & att[b]["docs"])) for a, b in sorted(va) if att[a]["docs"] & att[b]["docs"]]
    w(f"VOWEL ALTERNANTS ON A COMMON DOCUMENT ({len(shared)} of {len(va)}): " + "; ".join(f"{a}/{b} [{', '.join(d[:3])}]" for a, b, d in shared[:16]) + (" ..." if len(shared) > 16 else ""))
    w()
    r = results["vowel_alternant_final"]
    if len(va) < 20:
        verdict = "UNDERPOWERED"
    elif r["observed"]["same_document"] > r["null"]["same_document_p99"]:
        verdict = "CONTRASTIVE_FORMS"
    elif r["observed"]["same_document"] < r["null"]["same_document_p01"]:
        verdict = "ORTHOGRAPHIC_LEANING"
    else:
        verdict = "INDETERMINATE"
    w("VERDICT (vowel-alternant final pairs)")
    w(f"  {verdict}")
    w(f"  rule: >=20 pairs [{len(va)}]; CONTRASTIVE if same-document rate {r['observed']['same_document']:.3f} > null 99th pct {r['null']['same_document_p99']:.3f}; "
      f"ORTHOGRAPHIC if < null 1st pct {r['null']['same_document_p01']:.3f}.")
    w("  CONTRASTIVE means the alternants stand side by side on documents more than frequency-matched random")
    w("  word pairs do -- they are not free spellings of one word; what the contrast means is not asked.")
    w()
    hashes = {"corpus": r687.sha256(r687.CORPUS)}
    w("INPUT HASHES")
    w(f"  corpus: {hashes['corpus']}")
    w()
    w("Outputs:")
    for p in (OUT_JSON, OUT_PAIRS):
        w(f"  {p.relative_to(ROOT).as_posix()}")
    result = {"round": "r698", "seed": SEED, "replicates": N_REP, "classes": {k: len(v) for k, v in classes.items()},
              "results": results, "vowel_alternants_sharing_document": [[a, b, d] for a, b, d in shared],
              "verdict": verdict, "input_hashes": hashes}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
