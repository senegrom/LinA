"""
R696 -- STEM-LEVEL NAME EQUATIONS ACROSS THE ONOMASTIC BRIDGE, WITH A FALSE-DISCOVERY ESTIMATE
==============================================================================================

R693 established that the attested beginnings (first two signs) of Linear A
entry words recur as the beginnings of Linear B names beyond phonotactics and
beyond LB common words. If names crossed from the Minoan records into the
Mycenaean ones, some should match at the level of the whole stem, with Linear
B adding its own (Greek) ending. R644 counted only exact whole-word homographs
(13, null). This round counts STEM matches and estimates how many are chance.

Definitions. A Linear A word W of n >= 3 plain signs and a Linear B word N
match at the STEM level when their longest common prefix (LCP) is >= 3 signs
and >= n-1 (all of W, or all but its final sign, opens N); FULL when LCP = n =
len(N). Signs are compared after subscript normalisation; numbered LA signs
match nothing.

Tests (pre-registered):
  T1  ENRICHMENT IN NAMES. Share of LA entry words with >= 1 stem match among
      LB NAME words minus the share among LB non-name words; null = permute the
      name / non-name labels over LB words (10,000).
  T2  CHANCE MATCHES. Surrogate LA words from an order-2 Markov model of LA
      entry words (length distribution preserved; unattested words only);
      2,000 surrogate sets of the observed size; P(surrogate matched share >=
      observed) and FDR = E[surrogate matched words] / observed matched words.
  T3  ENDING CORRESPONDENCE. Among stem matches where the LA final sign is the
      one that differs (LCP = n-1), tabulate LA final vowel x LB vowel at that
      position; G-statistic against permutation of the LB continuations over
      pairs (10,000). Needs >= 15 pairs.
  T4  REPLICATION on non-tablet syllabic words (roundels, vessels, metal,
      inked): T1 repeated (descriptive if < 50 words).
  D   The equation list with match type and the LB carriers
      (reports/r696/stem_equations.tsv).

Verdict rule (mechanical):
  EQUATIONS_ENRICHED      if T1 p < 0.01 AND T2 p < 0.01 AND FDR < 0.5;
  EQUATIONS_NOT_ENRICHED  if T1 p >= 0.05 or T2 p >= 0.05;
  INDETERMINATE           otherwise.  Ending correspondence: DETECTED if T3
                          p < 0.01 with >= 15 pairs, else NOT_DETECTED /
                          UNDERPOWERED.

Claim ceiling. An equation list with an FDR is a set of hypotheses, not
readings; no individual pair is promoted, no name is identified as a person
or place, and nothing follows for language affiliation. The LB name list is a
dependent digitisation (R679). Standard library only; deterministic.
"""
from __future__ import annotations

import collections
import importlib.util
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("r692", ROOT / "analysis" / "r692_language_typology_probes.py")
r692 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r692)

OUT_DIR = ROOT / "reports" / "r696"
OUT_JSON = OUT_DIR / "stem_equations.json"
OUT_TSV = OUT_DIR / "stem_equations.tsv"
OUT_RESULTS = ROOT / "analysis" / "r696_onomastic_stem_equations_results.txt"
SEED = 69620260905
N_PERM = 10000
N_SURR = 2000
VOWELS = "AEIOU"

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line)


def lcp(a, b):
    k = 0
    for x, y in zip(a, b):
        if x != y:
            break
        k += 1
    return k


def is_plain(sign):
    return r692.cv(sign) is not None


def stem_matches(word_signs, lb_index):
    """Return list of (lb_word, lcp, kind) for stem/full matches. lb_index: dict prefix(3) -> list of (word, signs)."""
    n = len(word_signs)
    if n < 3 or not all(is_plain(s) for s in word_signs):
        return []
    out = []
    key = tuple(word_signs[:3])
    for lb_word, lb_signs in lb_index.get(key, ()):
        k = lcp(word_signs, lb_signs)
        if k >= 3 and k >= n - 1:
            kind = "FULL" if (k == n == len(lb_signs)) else "STEM"
            out.append((lb_word, k, kind))
    return out


def build_index(lb_words):
    idx = collections.defaultdict(list)
    for wd in lb_words:
        s = r692.signs_of(wd)
        if len(s) >= 3:
            idx[tuple(s[:3])].append((wd, s))
    return idx


def matched_share(words, idx_names, idx_non):
    mn = sum(1 for ws in words if stem_matches(ws, idx_names))
    mx = sum(1 for ws in words if stem_matches(ws, idx_non))
    return mn / len(words), mx / len(words), mn, mx


def markov_model(words):
    starts = collections.Counter()
    trans = collections.defaultdict(collections.Counter)
    lengths = collections.Counter()
    for ws in words:
        lengths[len(ws)] += 1
        starts[(ws[0], ws[1])] += 1
        for i in range(2, len(ws)):
            trans[(ws[i - 2], ws[i - 1])][ws[i]] += 1
    marg = collections.Counter(s for ws in words for s in ws[2:])
    return starts, trans, marg, lengths


def sample_words(model, k, rng, exclude, max_tries=400000):
    starts, trans, marg, lengths = model
    s_keys, s_w = zip(*starts.items())
    l_keys, l_w = zip(*lengths.items())
    m_keys, m_w = zip(*marg.items())
    out = set()
    tries = 0
    while len(out) < k and tries < max_tries:
        tries += 1
        L = rng.choices(l_keys, weights=l_w)[0]
        ws = list(rng.choices(s_keys, weights=s_w)[0])
        while len(ws) < L:
            ctx = trans.get((ws[-2], ws[-1]))
            if ctx and rng.random() < 0.85:
                keys, wts = zip(*ctx.items())
                ws.append(rng.choices(keys, weights=wts)[0])
            else:
                ws.append(rng.choices(m_keys, weights=m_w)[0])
        t = tuple(ws)
        if t in exclude:
            continue
        out.add(t)
    return [list(t) for t in out]


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R696 -- STEM-LEVEL NAME EQUATIONS ACROSS THE ONOMASTIC BRIDGE, WITH FDR")
    w("=" * 78)
    w()
    w("CLAIM CEILING: hypotheses with a false-discovery estimate, not readings; no pair promoted,")
    w("no name identified as person or place, no affiliation claim; LB list is a dependent digitisation.")
    w(f"Seed={SEED}; label permutations={N_PERM}; surrogate sets={N_SURR}; stdlib only.")
    w()
    records = r692.load_la_layout()
    lb_lex, lb_names_all = r692.load_lb()
    lb_words = sorted(lb_lex)
    lb_names = sorted(lb_names_all & set(lb_words))
    lb_non = sorted(set(lb_words) - set(lb_names))
    idx_names, idx_non = build_index(lb_names), build_index(lb_non)

    entry_types = sorted({t for rec in records for t in rec["entries"]})
    entry_words = [r692.signs_of(t) for t in entry_types]
    eligible = [(t, ws) for t, ws in zip(entry_types, entry_words) if len(ws) >= 3 and all(is_plain(s) for s in ws)]
    words = [ws for _, ws in eligible]
    w(f"CENSUS: LA entry types={len(entry_types)}; eligible (>=3 plain signs)={len(words)}; LB names={len(lb_names)}; LB non-names={len(lb_non)}")
    share_n, share_x, mn, mx = matched_share(words, idx_names, idx_non)
    d_obs = share_n - share_x
    full_n = sum(1 for ws in words if any(k == "FULL" for _, _, k in stem_matches(ws, idx_names)))
    w(f"OBSERVED: stem-matched in LB names {mn} ({share_n:.3f}), in LB non-names {mx} ({share_x:.3f}); difference {d_obs:+.3f}; FULL matches in names {full_n}")
    w()

    # T1 label permutation
    rng = random.Random(SEED)
    all_lb = lb_names + lb_non
    flags = [True] * len(lb_names) + [False] * len(lb_non)
    ge = 0
    s = 0.0
    for _ in range(N_PERM):
        rng.shuffle(flags)
        names_p = [wd for wd, f in zip(all_lb, flags) if f]
        non_p = [wd for wd, f in zip(all_lb, flags) if not f]
        a, b, _, _ = matched_share(words, build_index(names_p), build_index(non_p))
        ge += (a - b) >= d_obs
        s += a - b
    p_t1 = (ge + 1) / (N_PERM + 1)
    w(f"T1  ENRICHMENT IN NAMES: difference {d_obs:+.3f} vs null mean {s / N_PERM:+.3f}; p = {p_t1:.4f}")

    # T2 surrogates
    model = markov_model(words)
    attested = {tuple(ws) for ws in words}
    rng2 = random.Random(SEED + 1)
    surr_matched = []
    surr_diff = []
    for _ in range(N_SURR):
        sw = sample_words(model, len(words), rng2, exclude=attested)
        a, b, cnt_n, _ = matched_share(sw, idx_names, idx_non)
        surr_matched.append(cnt_n)
        surr_diff.append(a - b)
    exp_chance = sum(surr_matched) / N_SURR
    p_t2 = (sum(1 for c in surr_matched if c >= mn) + 1) / (N_SURR + 1)
    fdr = exp_chance / mn if mn else None
    w(f"T2  CHANCE MATCHES (unattested Markov surrogates): expected name-matched words {exp_chance:.1f} vs observed {mn}; "
      f"P(surrogate >= observed) = {p_t2:.4f}; FDR = {fdr if fdr is None else round(fdr, 3)}; surrogate mean difference {sum(surr_diff) / N_SURR:+.3f}")
    w()

    # D equations + T3 endings
    equations = []
    ending_pairs = []
    continuation = collections.Counter()
    for t, ws in eligible:
        ms = stem_matches(ws, idx_names)
        if not ms:
            continue
        for lb_word, k, kind in ms:
            lb_s = r692.signs_of(lb_word)
            equations.append((t, lb_word, k, kind, len(ws), len(lb_s)))
            if k == len(ws) - 1:
                ending_pairs.append((ws[-1], lb_s[len(ws) - 1]))
            elif k == len(ws) < len(lb_s):
                continuation[lb_s[len(ws)]] += 1
    with OUT_TSV.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("la_word\tlb_name\tlcp\tkind\tla_len\tlb_len\n")
        for row in sorted(equations):
            fh.write("\t".join(str(x) for x in row) + "\n")
    w(f"D   equations listed: {len(equations)} (LA words with >= 1 name match: {mn}); LB continuation signs after a fully-matched LA word: "
      + ", ".join(f"{k}:{v}" for k, v in continuation.most_common(8)))
    w()

    def vowel(sign):
        c = r692.cv(sign)
        return c[1] if c else None

    vpairs = [(vowel(a), vowel(b)) for a, b in ending_pairs if vowel(a) and vowel(b)]
    table = collections.Counter(vpairs)

    def g_of(pairs):
        cnt = collections.Counter(pairs)
        ra = collections.Counter(a for a, _ in pairs)
        cb = collections.Counter(b for _, b in pairs)
        n = len(pairs)
        g = 0.0
        for (a, b), o in cnt.items():
            e = ra[a] * cb[b] / n
            if o > 0 and e > 0:
                g += 2 * o * math.log(o / e)
        return g

    if len(vpairs) >= 15:
        g_obs = g_of(vpairs)
        rng3 = random.Random(SEED + 2)
        bs = [b for _, b in vpairs]
        ge3 = 0
        s3 = 0.0
        for _ in range(N_PERM):
            rng3.shuffle(bs)
            g = g_of(list(zip([a for a, _ in vpairs], bs)))
            ge3 += g >= g_obs
            s3 += g
        p_t3 = (ge3 + 1) / (N_PERM + 1)
        t3_status = "DETECTED" if p_t3 < 0.01 else "NOT_DETECTED"
    else:
        g_obs, p_t3, s3, t3_status = None, None, None, "UNDERPOWERED"
    w(f"T3  ENDING CORRESPONDENCE (LA final vowel x LB vowel at that position; pairs={len(vpairs)}): "
      + (f"G={g_obs:.2f} null={s3 / N_PERM:.2f} p={p_t3:.4f} -> {t3_status}" if g_obs is not None else t3_status))
    if table:
        w("    table (LA->LB : count): " + ", ".join(f"{a}->{b}:{c}" for (a, b), c in sorted(table.items(), key=lambda kv: -kv[1])))
    w()

    # T4 replication on non-tablet words
    rep_types = sorted({t for rec in records if rec["support"] not in ("Tablet", "Stone vessel") for t in rec["words"]} - set(entry_types))
    rep_words = [r692.signs_of(t) for t in rep_types]
    rep_words = [ws for ws in rep_words if len(ws) >= 3 and all(is_plain(s) for s in ws)]
    if rep_words:
        a, b, rn, rx = matched_share(rep_words, idx_names, idx_non)
        rng4 = random.Random(SEED + 3)
        flags = [True] * len(lb_names) + [False] * len(lb_non)
        ge4 = 0
        s4 = 0.0
        for _ in range(N_PERM):
            rng4.shuffle(flags)
            names_p = [wd for wd, f in zip(all_lb, flags) if f]
            non_p = [wd for wd, f in zip(all_lb, flags) if not f]
            pa, pb, _, _ = matched_share(rep_words, build_index(names_p), build_index(non_p))
            ge4 += (pa - pb) >= (a - b)
            s4 += pa - pb
        p_t4 = (ge4 + 1) / (N_PERM + 1)
        w(f"T4  REPLICATION on non-tablet syllabic words (n={len(rep_words)}{'; descriptive' if len(rep_words) < 50 else ''}): "
          f"matched in names {rn} ({a:.3f}) vs non-names {rx} ({b:.3f}); difference {a - b:+.3f} (null {s4 / N_PERM:+.3f}) p={p_t4:.4f}")
    else:
        a = b = p_t4 = None
        w("T4  REPLICATION: no eligible non-tablet words")
    w()

    if p_t1 < 0.01 and p_t2 < 0.01 and fdr is not None and fdr < 0.5:
        verdict = "EQUATIONS_ENRICHED"
    elif p_t1 >= 0.05 or p_t2 >= 0.05:
        verdict = "EQUATIONS_NOT_ENRICHED"
    else:
        verdict = "INDETERMINATE"
    w("VERDICT")
    w(f"  {verdict}; ending correspondence {t3_status}")
    w(f"  rule: ENRICHED iff T1 p<0.01 [{p_t1:.4f}] & T2 p<0.01 [{p_t2:.4f}] & FDR<0.5 [{fdr if fdr is None else round(fdr, 3)}]; NOT_ENRICHED iff T1 or T2 p>=0.05.")
    w("  An enriched list means more LA name-stems open LB names than phonotactics or common Greek words")
    w("  explain; the listed pairs are hypotheses carrying the stated FDR, never readings.")
    w()
    hashes = {"corpus": r692.r687.sha256(r692.CORPUS), "lb_lexicon": r692.r687.sha256(r692.LB_LEXICON), "lb_names": r692.r687.sha256(r692.LB_NAMES)}
    w("INPUT HASHES")
    for k, v in hashes.items():
        w(f"  {k}: {v}")
    w()
    w("Outputs:")
    for p in (OUT_JSON, OUT_TSV):
        w(f"  {p.relative_to(ROOT).as_posix()}")
    result = {"round": "r696", "seed": SEED, "label_permutations": N_PERM, "surrogate_sets": N_SURR,
              "census": {"entry_types": len(entry_types), "eligible_words": len(words), "lb_names": len(lb_names), "lb_non_names": len(lb_non)},
              "observed": {"matched_in_names": mn, "matched_in_non_names": mx, "share_names": share_n, "share_non": share_x,
                           "difference": d_obs, "full_matches_in_names": full_n},
              "t1": {"p": p_t1, "null_mean_difference": s / N_PERM},
              "t2": {"expected_chance_matched": exp_chance, "p": p_t2, "fdr": fdr, "surrogate_mean_difference": sum(surr_diff) / N_SURR},
              "t3": {"pairs": len(vpairs), "g": g_obs, "p": p_t3, "status": t3_status,
                     "table": {f"{a}->{b}": c for (a, b), c in table.items()}},
              "t4": {"n_words": len(rep_words), "share_names": a, "share_non": b, "p": p_t4},
              "equations": len(equations), "lb_continuations": dict(continuation.most_common(12)),
              "verdict": verdict, "input_hashes": hashes}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
