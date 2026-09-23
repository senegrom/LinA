"""
R705 -- WHERE DOES LINEAR A ADD MATERIAL? ONE-SIGN EDGE-ADDITION PAIRS, WITH LINEAR B AS POSITIVE CONTROL
=========================================================================================================

Question. A word type W of >= 3 signs is a RIGHT-addition when W minus its last
sign is itself an attested word type (X / X-s), and a LEFT-addition when W minus
its first sign is (X / s-X). A suffixing language re-uses stems with endings
and enclitics, so its lexicon holds more right-additions, relative to
left-additions, than its own phonotactics would produce by chance; Linear B
(Greek: -jo, -de, -qe, -pi ...) should show exactly that. R692 Q6 found that
Linear A lacks Linear B's suffixal ENTROPY signature. This round asks the
complementary, direct question: does Linear A add material at the right edge,
the left edge, or neither, beyond its own phonotactics?

Lexicons. Linear A: every word type of >= 2 signs in the corpus whose signs are
all sign names (plain or numbered; subscript variants distinct). Linear B: the
word types of data/external/zolden/lb_lexicon.tsv (a dependent digitisation,
R679), as loaded by R692.

Statistic. rho = ln((R + 0.5) / (L + 0.5)), R and L the right- and left-addition
pair counts. Surrogate lexicons of the same size (distinct words of >= 2 signs)
are generated from each script's OWN lexicon by:
  PRIMARY  a first-order Markov chain with start and end states, length-matched
           to the real lengths (buckets 2, 3, 4, 5, 6, 7+);
  S1       the same chain with natural lengths;
  S2       position-specific independent draws (first / medial / last sign
           pools) with the real length distribution.
N_SURR surrogate lexicons per null and script. p_right = P(rho_null >= rho_obs),
p_left = P(rho_null <= rho_obs), with the +1 correction.

Positive control and power (pre-registered). Linear B must show a right bias
(p_right < 0.01) under all three nulls, or the verdict is CONTROL_FAIL. Power at
Linear A's size: N_SUB token-samples of the Linear B lexicon (tokens drawn by
attested frequency, as many as Linear A has word tokens); each sub-lexicon is
tested against 99 primary-null surrogates of its own; power = share with
rho_obs above all 99 (p <= 0.01).

Disclosure. The three nulls were scouted on Linear B only before this file was
written (full lexicon: right/left obs-to-null ratios 1.17/0.85 length-matched
Markov, 1.63/1.17 natural Markov, 2.44/1.82 positional). Linear A was not
scored before this run.

Verdict rule (mechanical, primary null):
  CONTROL_FAIL           Linear B p_right >= 0.01 under any null;
  LEFT_EDGE_BIAS         Linear A p_left < 0.01;
  RIGHT_EDGE_BIAS        Linear A p_right < 0.01;
  NO_EDGE_BIAS_POWERED   neither, and Linear B size-matched power >= 0.80;
  UNDERPOWERED           neither, and power < 0.80.
Secondary nulls are reported, not scored. Added-sign inventories at each edge
are descriptive.

Claim ceiling. A typological property of the attested lexicons: where word
types that share a stem differ. It does not identify any affix's function or
value, read a word, or bear on affiliation. Truncated words in damaged records
can masquerade as pairs in Linear A; the added-sign inventories are reported so
that a truncation artefact (added signs distributed like the sign frequencies)
can be told from recurrent affixes. Standard library only; deterministic.
"""
from __future__ import annotations

import bisect
import collections
import importlib.util
import json
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


r692 = _load("r692", "analysis/r692_language_typology_probes.py")

CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_DIR = ROOT / "reports" / "r705"
OUT_JSON = OUT_DIR / "edge_addition_direction.json"
OUT_RESULTS = ROOT / "analysis" / "r705_edge_addition_direction_results.txt"
SEED = 70520260923
N_SURR = 300
N_SUB = 40
N_SUB_SURR = 99
MAX_LEN = 25
SIGN_RE = re.compile(r"[A-Z]+[AEIOU][₂₃]?|[AEIOU][₂₃]?|\*\d+[A-Z]?")

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line)


# ----------------------------------------------------------------------------
# lexicons
# ----------------------------------------------------------------------------

def la_lexicon() -> tuple[list[tuple], int]:
    d = json.loads(CORPUS.read_text(encoding="utf-8"))
    types, tokens = set(), 0
    for r in d.values():
        for t in r.get("transliteratedWords") or []:
            if "-" in t and all(s and SIGN_RE.fullmatch(s) for s in t.split("-")):
                types.add(tuple(t.split("-")))
                tokens += 1
    return sorted(types), tokens


def lb_lexicon() -> tuple[list[tuple], dict]:
    lex, _ = r692.load_lb()
    counts = {tuple(wd.split("-")): c for wd, c in lex.items()}
    return sorted(counts), counts


# ----------------------------------------------------------------------------
# pairs
# ----------------------------------------------------------------------------

def pair_counts(lex) -> tuple[int, int]:
    s = set(lex)
    left = right = 0
    for wd in s:
        if len(wd) >= 3:
            left += wd[1:] in s
            right += wd[:-1] in s
    return left, right


def rho(left: int, right: int) -> float:
    return math.log((right + 0.5) / (left + 0.5))


def added_signs(lex):
    s = set(lex)
    lc, rc = collections.Counter(), collections.Counter()
    for wd in s:
        if len(wd) >= 3:
            if wd[1:] in s:
                lc[wd[0]] += 1
            if wd[:-1] in s:
                rc[wd[-1]] += 1
    return lc, rc


def bucket(n: int) -> int:
    return min(n, 7)


# ----------------------------------------------------------------------------
# surrogate generators
# ----------------------------------------------------------------------------

class Chain:
    def __init__(self, lex):
        trans = collections.defaultdict(collections.Counter)
        for wd in lex:
            seq = ("<s>",) + wd + ("</s>",)
            for a, b in zip(seq, seq[1:]):
                trans[a][b] += 1
        self.succ = {}
        for a, c in trans.items():
            keys = list(c.keys())
            cum, tot = [], 0
            for k in keys:
                tot += c[k]
                cum.append(tot)
            self.succ[a] = (keys, cum, tot)

    def word(self, rng):
        out = []
        cur = "<s>"
        while True:
            keys, cum, tot = self.succ[cur]
            cur = keys[bisect.bisect_right(cum, rng.random() * tot)]
            if cur == "</s>":
                return tuple(out)
            out.append(cur)
            if len(out) > MAX_LEN:
                return None


def gen_chain(chain, lex, rng, length_matched: bool, max_tries: int = 3_000_000):
    n = len(lex)
    need = collections.Counter(bucket(len(wd)) for wd in lex) if length_matched else None
    out = set()
    tries = 0
    while len(out) < n and tries < max_tries:
        tries += 1
        wd = chain.word(rng)
        if wd is None or len(wd) < 2 or wd in out:
            continue
        if length_matched:
            b = bucket(len(wd))
            if need[b] <= 0:
                continue
            need[b] -= 1
        out.add(wd)
    return out, len(out) == n


class Positional:
    def __init__(self, lex):
        def cumu(counter):
            keys = list(counter.keys())
            cum, tot = [], 0
            for k in keys:
                tot += counter[k]
                cum.append(tot)
            return keys, cum, tot
        self.first = cumu(collections.Counter(wd[0] for wd in lex))
        self.last = cumu(collections.Counter(wd[-1] for wd in lex))
        self.mid = cumu(collections.Counter(s for wd in lex for s in wd[1:-1]))
        self.lengths = [len(wd) for wd in lex]

    @staticmethod
    def draw(pool, rng):
        keys, cum, tot = pool
        return keys[bisect.bisect_right(cum, rng.random() * tot)]

    def lexicon(self, n, rng):
        out = set()
        tries = 0
        while len(out) < n and tries < 3_000_000:
            tries += 1
            m = rng.choice(self.lengths)
            wd = (self.draw(self.first, rng),) + tuple(self.draw(self.mid, rng) for _ in range(m - 2)) + (self.draw(self.last, rng),)
            out.add(wd)
        return out, len(out) == n


def null_distribution(lex, kind, n_surr, rng):
    chain = Chain(lex) if kind in ("primary", "S1") else None
    pos = Positional(lex) if kind == "S2" else None
    rhos, lefts, rights, incomplete = [], [], [], 0
    for _ in range(n_surr):
        if kind == "primary":
            sur, ok = gen_chain(chain, lex, rng, True)
        elif kind == "S1":
            sur, ok = gen_chain(chain, lex, rng, False)
        else:
            sur, ok = pos.lexicon(len(lex), rng)
        incomplete += not ok
        left, right = pair_counts(sur)
        lefts.append(left)
        rights.append(right)
        rhos.append(rho(left, right))
    return rhos, lefts, rights, incomplete


def score(lex, kind, n_surr, rng):
    left, right = pair_counts(lex)
    r_obs = rho(left, right)
    rhos, lefts, rights, incomplete = null_distribution(lex, kind, n_surr, rng)
    p_right = (sum(1 for x in rhos if x >= r_obs) + 1) / (n_surr + 1)
    p_left = (sum(1 for x in rhos if x <= r_obs) + 1) / (n_surr + 1)
    ml, mr = sum(lefts) / n_surr, sum(rights) / n_surr
    return {"left": left, "right": right, "rho": r_obs, "null_rho_mean": sum(rhos) / n_surr,
            "delta": r_obs - sum(rhos) / n_surr, "null_left_mean": ml, "null_right_mean": mr,
            "left_obs_over_null": left / ml if ml else None, "right_obs_over_null": right / mr if mr else None,
            "p_right": p_right, "p_left": p_left, "incomplete_surrogates": incomplete}


# ----------------------------------------------------------------------------
# main
# ----------------------------------------------------------------------------

def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R705 -- WHERE DOES LINEAR A ADD MATERIAL? ONE-SIGN EDGE-ADDITION PAIRS, LINEAR B AS POSITIVE CONTROL")
    w("=" * 78)
    w()
    w("CLAIM CEILING: where attested word types sharing a stem differ; no affix function, value, reading or")
    w("affiliation. DISCLOSURE: the three nulls were scouted on Linear B only before the run; Linear A unscored.")
    w(f"Seed={SEED}; surrogate lexicons={N_SURR} per null and script; power: {N_SUB} LB token-samples x {N_SUB_SURR} surrogates; stdlib only.")
    w()
    la, la_tokens = la_lexicon()
    lb, lb_counts = lb_lexicon()
    w(f"LEXICONS: Linear A {len(la)} word types ({la_tokens} tokens); Linear B {len(lb)} word types")
    w()
    rng = random.Random(SEED)
    results = {}
    for script, lex in (("LB", lb), ("LA", la)):
        results[script] = {}
        for kind in ("primary", "S1", "S2"):
            res = score(lex, kind, N_SURR, rng)
            results[script][kind] = res
        lc, rc = added_signs(lex)
        results[script]["added_left"] = lc.most_common(12)
        results[script]["added_right"] = rc.most_common(12)
    for script in ("LB", "LA"):
        p = results[script]["primary"]
        w(f"{script}: left-addition pairs {p['left']}, right-addition pairs {p['right']}; rho {p['rho']:+.3f}")
        for kind, label in (("primary", "length-matched Markov (primary)"), ("S1", "natural-length Markov"), ("S2", "positional independent")):
            r = results[script][kind]
            w(f"    {label:<32} null L {r['null_left_mean']:7.1f} R {r['null_right_mean']:7.1f}; obs/null L {r['left_obs_over_null']:.2f} "
              f"R {r['right_obs_over_null']:.2f}; delta rho {r['delta']:+.3f}; p_right {r['p_right']:.4f} p_left {r['p_left']:.4f}"
              + (f" [{r['incomplete_surrogates']} incomplete]" if r["incomplete_surrogates"] else ""))
        lt = sum(c for _, c in results[script]["added_left"])
        rt = sum(c for _, c in results[script]["added_right"])
        w("    added at the LEFT edge: " + ", ".join(f"{s} {c}" for s, c in results[script]["added_left"]))
        w("    added at the RIGHT edge: " + ", ".join(f"{s} {c}" for s, c in results[script]["added_right"]))
        w()

    # power at Linear A's size: Linear B token samples
    keys = list(lb_counts)
    cum, tot = [], 0
    for k in keys:
        tot += lb_counts[k]
        cum.append(tot)
    rng_p = random.Random(SEED + 1)
    detected, sub_deltas, sub_sizes = 0, [], []
    for _ in range(N_SUB):
        sub = sorted({keys[bisect.bisect_right(cum, rng_p.random() * tot)] for _ in range(la_tokens)})
        sub = [wd for wd in sub if len(wd) >= 2]
        sub_sizes.append(len(sub))
        left, right = pair_counts(sub)
        r_obs = rho(left, right)
        chain = Chain(sub)
        rhos = []
        for _ in range(N_SUB_SURR):
            sur, _ = gen_chain(chain, sub, rng_p, True)
            rhos.append(rho(*pair_counts(sur)))
        detected += r_obs > max(rhos)
        sub_deltas.append(r_obs - sum(rhos) / N_SUB_SURR)
    power = detected / N_SUB
    sub_deltas.sort()
    w(f"POWER AT LINEAR A'S SIZE: {N_SUB} Linear B token-samples of {la_tokens} tokens (median {sorted(sub_sizes)[N_SUB // 2]} types): "
      f"right bias detected (p <= 0.01) in {detected}/{N_SUB} = {power:.2f}; delta rho median {sub_deltas[N_SUB // 2]:+.3f} "
      f"(5th {sub_deltas[int(0.05 * N_SUB)]:+.3f}, 95th {sub_deltas[int(0.95 * N_SUB)]:+.3f})")
    w()

    lb_ok = all(results["LB"][k]["p_right"] < 0.01 for k in ("primary", "S1", "S2"))
    la_p = results["LA"]["primary"]
    if not lb_ok:
        verdict = "CONTROL_FAIL"
    elif la_p["p_left"] < 0.01:
        verdict = "LEFT_EDGE_BIAS"
    elif la_p["p_right"] < 0.01:
        verdict = "RIGHT_EDGE_BIAS"
    elif power >= 0.80:
        verdict = "NO_EDGE_BIAS_POWERED"
    else:
        verdict = "UNDERPOWERED"

    def lab(r):
        return "LEFT" if r["p_left"] < 0.01 else ("RIGHT" if r["p_right"] < 0.01 else "none")

    w("VERDICT")
    w(f"  {verdict}")
    w(f"  rule: control = LB p_right < 0.01 under all nulls [{', '.join(f'{results['LB'][k]['p_right']:.4f}' for k in ('primary', 'S1', 'S2'))}]; "
      f"LA primary p_left {la_p['p_left']:.4f}, p_right {la_p['p_right']:.4f}; size-matched LB power {power:.2f}.")
    w(f"  secondary nulls for Linear A (reported, not scored): S1 {lab(results['LA']['S1'])}, S2 {lab(results['LA']['S2'])}")
    w(f"  magnitude: delta rho Linear A {la_p['delta']:+.3f}; Linear B full lexicon {results['LB']['primary']['delta']:+.3f}; "
      f"Linear B at Linear A's size (median) {sub_deltas[N_SUB // 2]:+.3f}")
    w()
    hashes = {"corpus": r692.r687.sha256(CORPUS), "lb_lexicon": r692.r687.sha256(r692.LB_LEXICON)}
    w("INPUT HASHES")
    for k, v in hashes.items():
        w(f"  {k}: {v}")
    w()
    w("Outputs:")
    w(f"  {OUT_JSON.relative_to(ROOT).as_posix()}")
    out = {"round": "r705", "seed": SEED, "surrogates": N_SURR, "lexicons": {"LA_types": len(la), "LA_tokens": la_tokens, "LB_types": len(lb)},
           "results": results, "power": {"samples": N_SUB, "surrogates_each": N_SUB_SURR, "detected": detected, "power": power,
                                          "delta_median": sub_deltas[N_SUB // 2], "delta_p05": sub_deltas[int(0.05 * N_SUB)],
                                          "delta_p95": sub_deltas[int(0.95 * N_SUB)], "median_types": sorted(sub_sizes)[N_SUB // 2]},
           "control_pass": lb_ok, "verdict": verdict, "input_hashes": hashes}
    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
