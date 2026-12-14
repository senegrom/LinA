"""
R744 -- THE COMMODITY MIX BY DATE (registered: docs/R744_COMMODITY_MIX_BY_DATE_REGISTRATION.md)
===============================================================================================

Question. R712's C16 says that the corpus is diachronically flat: that the commodity mix differs by place and not by
time. It rests on R458, whose strata are sites (early: Phaistos and Petras; late: Haghia Triada, Zakros, Khania),
whose label turns on single documents (R742) and which prints FLAT with no early data at all. Do the commodity signs
of the documents of account differ between early and late find contexts when the strata are taken by DATE, and could
this corpus show such a difference if there were one?

The registration governs: this script implements it, and where the two differ the registration is right. In short:
- Population and dates: reports/r744/dating.tsv (analysis/r744_dating_table.py): the records on the supports of
  account, each with the period that Younger's page names for it, its find spot and the document it belongs to.
  EARLY is Middle Minoan, LATE is LM I; a document of another period or of none is left out.
- Commodity tokens: R458's own reader (its classes and its commodity_base()) with the one addition of R733's lexicon,
  the token QI as the sheep (OVIS). The unit is the document; only documents with a commodity token enter a test.
- Statistic: R458's chi_square_2xk on the pooled tokens of the two strata, the claim's own statistic.
- Test (the one that decides): the stratum labels are permuted over the documents WITHIN bins of document size (the
  number of commodity tokens: BINS, made by a rule from the late stratum's sizes), N_MAIN times. An early stratum of
  small fragments is then compared with late documents of its size bins, not with whole ledgers. A p within three
  Monte Carlo standard errors of ALPHA is no call.
- Robustness: the call must stand with each early document, and each early find spot, left out in turn, or it is no
  call.
- Positive control (the world of Haghia Triada): planted early strata with the real early profile of sizes, each
  document drawn from Khania with probability f and from Haghia Triada otherwise, set against the rest of Haghia
  Triada: two places of one date whose mixes are known to differ. Two checks of the instrument: the rejection rate
  at f = 0 (SIZE_GATE) and Khania against Haghia Triada at full size (FULL_GATE).
- Verdict: FLAT_WITHIN_POWER (no difference, robust, power at f = 1 of POWER_MIN or more), DIFFERENCE_CONFOUNDED (a
  robust difference: no site holds both strata, so time and place cannot be separated), NOT_DECIDABLE (anything else),
  INSTRUMENT_FAIL (a check fails).
- Reported, with no weight in the verdict: the total variation distance; a distance that weighs each document once;
  two other nulls (donors cut down to the early sizes; R458's kind of unstratified permutation); the arms of ARMS;
  where the observed statistic stands among the planted ones; and of the planted sets: the test against the whole
  late stratum, a second planted difference (the two largest documents alone), the whole rule with its
  leave-one-outs, the rate by pair of large donors, the rate at which the unstratified test rejects nulls, and
  planted nulls at the real sizes (the test's level where the two large early documents are, as they are, the
  largest of their size bins).

Modes: `--selftest` runs the synthetic checks alone (no corpus is read); `--margins` prints the margins of the strata
(documents, documents with a commodity token, tokens, sizes, the reader's reach; no token is tabulated by class and
no statistic is computed); with no argument the registered run, which stops unless the registration, the dating
table, its script, R458's script and the layer are the pinned files.
Outputs: reports/r744/commodity_mix_by_date.json, analysis/r744_commodity_mix_by_date_results.txt.
Claim ceiling. A comparison of counts of commodity signs between dated groups of documents; no reading, value, name
or affiliation, and no date is established here.
Standard library only; every random draw from a seeded generator; no value depends on the order of a set.
"""
from __future__ import annotations

import collections
import hashlib
import importlib.util
import json
import math
import random
import sys
from array import array
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAYER = ROOT / "data" / "corpus_current" / "linear_a_current.json"
DATING = ROOT / "reports" / "r744" / "dating.tsv"
DATING_SCRIPT = ROOT / "analysis" / "r744_dating_table.py"
R458_SCRIPT = ROOT / "analysis" / "r458_diachronic_axis.py"
REGISTRATION = ROOT / "docs" / "R744_COMMODITY_MIX_BY_DATE_REGISTRATION.md"
OUT_DIR = ROOT / "reports" / "r744"
OUT_JSON = OUT_DIR / "commodity_mix_by_date.json"
OUT_RESULTS = ROOT / "analysis" / "r744_commodity_mix_by_date_results.txt"

LAYER_SHA256 = "2a2a7e7590348bfd26785b1a6743dab1b7b58b2b885f8559da6872065e8e5208"      # the layer as R743 left it
PINS = {        # the text (line ends LF) of each input that the run reads or calls; empty until it is fixed
    "dating": "8963da64c1f853dcef9539c88201f9e048d6ce65e416877f448a4ce0c386c29f",
    "dating_script": "f737fcdf315c297297da6b8e86a26c577729a5d29b1b59983fd5b96ded6dd947",
    "r458_script": "8c797e1e99233a8a93e02e677aed381f93a3aff7640a6d066a5de2b72428b73a",
    "registration": "bfd6355b3535eaff9f007b33e50f0925de72ef241965d12af2dc20a170f8fa2c",
}

# ------------------------------------------------------------------------------------------ registered constants
EARLY_PERIODS = ("MMIA", "MMIB", "MMII", "MMIIA", "MMIIB", "MMIII", "MMIIIA", "MMIIIB")
LATE_PERIODS = ("LMI", "LMIA", "LMIB")
EARLY, LATE, OTHER, UNDATED = "EARLY", "LATE", "OTHER", "UNDATED"
QI_IS = "OVIS"                                             # R733's lexicon: the token QI is the sheep
BIN_MIN = 15                                                # the rule: the narrowest ranges with so many LATE documents
BINS = ((1, 1), (2, 2), (3, 4), (5, 7), (8, 10 ** 9))       # commodity tokens per document, by that rule
FIRST_BINS = ((1, 1), (2, 2), (3, 3), (4, 5), (6, 8), (9, 10 ** 9))  # the lead's first bins, drawn by eye: an arm
WIDE_MIN = 20                                               # the same rule with a larger number: an arm
WIDE_BINS = ((1, 1), (2, 2), (3, 4), (5, 10 ** 9))
ALPHA = 0.05
NEAR_LINE_SE = 3.0                                          # a p at most this many standard errors from ALPHA: no call
N_MAIN, N_LOO, N_ARM, N_FULL = 1_000_000, 1_000_000, 200_000, 100_000
N_THIN, N_LABEL = 200_000, 200_000
F_GRID = (0.0, 0.25, 0.5, 0.75, 1.0)
B_PC, N_PC = 2_000, 2_000                                   # planted sets per f, permutations per planted set
RULE_SETS = 300                                             # planted sets of f = 0 and of f = 1 for the whole rule
LARGEST = 2                                                 # the second planted difference: this many largest alone
POWER_MIN = 0.80
SIZE_GATE = ALPHA + 3.0 * math.sqrt(ALPHA * (1 - ALPHA) / B_PC)     # the rejection rate at f = 0 may not exceed it
FULL_GATE = 0.001                                           # Khania against Haghia Triada at full size: p at most
REFERENCE_SITE, ALTERNATIVE_SITE = "Haghia Triada", "Khania"
SEEDS = {"main": 744_001, "loo": 744_100, "loo_spot": 744_150, "arm": 744_200, "full": 744_300, "thin": 744_400,
         "label": 744_500, "planted": 744_600, "planted_largest": 744_650, "planted_exact": 744_660,
         "selftest": 744_900,
         # one seed per planted set: the base + the set (planted_test: + 100,000 times the index of f as well).
         # The whole rule on a planted set: rule + 1,000,000 times the index of f + 100 times the set (rule_exact +
         # 100 times the set), and then + the place in the profile of the document left out, or + 50 + k for the
         # k-th find spot of more than one document; places and k from 0.
         "planted_test": 10_000_000, "unstratified_on_planted": 20_000_000, "largest_test": 30_000_000,
         "whole_late_test": 40_000_000, "rule": 50_000_000, "exact_test": 60_000_000, "rule_exact": 70_000_000}
ARMS = ("no doubted dates", "MM II alone", "MM III alone", "MM II early; MM III and LM I late",
        "late = Haghia Triada alone", "the first bins (1; 2; 3; 4-5; 6-8; 9 or more)", "one size per bin",
        "the rule of the bins at 20 (1; 2; 3-4; 5 or more)")
EPS = 1e-9

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def text_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _load(name: str):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "analysis" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ------------------------------------------------------------------------------------------- reader and documents
def read_record(rec: dict) -> dict:
    """A record as the reader sees it: its commodity tokens in their order (R458's classes and its commodity_base(),
    and the token QI as OVIS), the number of its logogram tokens (R458's class LOGO, and QI), and the number of its
    commodity tokens that are written with a lost element (a '[' in the token)."""
    r458 = _load("r458_diachronic_axis")
    tokens, logograms, lost = [], 0, 0
    for cls, v in r458.tokens_classified(rec.get("transliteratedWords") or []):
        base = None
        if cls == "LOGO":
            logograms += 1
            base = r458.commodity_base(v)
        elif v == "QI":
            logograms += 1
            base = QI_IS
        if base:
            tokens.append(base)
            lost += 1 if "[" in v else 0
    return {"tokens": tokens, "logograms": logograms, "lost_element": lost}


def commodity_tokens(rec: dict) -> list:
    return read_record(rec)["tokens"]


def stratum_of(period: str) -> str:
    if not period:
        return UNDATED
    if period in EARLY_PERIODS:
        return EARLY
    if period in LATE_PERIODS:
        return LATE
    return OTHER


def documents(layer: dict, rows: list) -> list:
    """The documents of the dating table, in its order: {'id', 'site', 'period', 'doubted', 'find_spot', 'spot',
    'stratum', 'records', 'tokens', 'logograms', 'lost_element'}. The records of one document have one period, one
    find spot and one site (checked). 'spot' is the site with the find spot, or the document itself where the head
    names no find spot."""
    docs = collections.OrderedDict()
    for r in rows:
        d = docs.setdefault(r["document"], {"id": r["document"], "site": r["site"], "period": r["period"],
                                            "doubted": r["doubted"], "find_spot": r["find_spot"], "records": [],
                                            "tokens": [], "logograms": 0, "lost_element": 0})
        if (d["period"], d["doubted"], d["site"], d["find_spot"]) != (r["period"], r["doubted"], r["site"],
                                                                      r["find_spot"]):
            raise SystemExit(f"the records of {r['document']!r} differ in period, doubt, find spot or site")
        got = read_record(layer[r["record"]])
        d["records"].append(r["record"])
        d["tokens"] += got["tokens"]
        d["logograms"] += got["logograms"]
        d["lost_element"] += got["lost_element"]
    for d in docs.values():
        d["stratum"] = stratum_of(d["period"])
        d["spot"] = f"{d['site']}, {d['find_spot']}" if d["find_spot"] else f"{d['id']} (no find spot named)"
    return list(docs.values())


def size_bin(n: int, bins: tuple = BINS) -> int:
    for i, (lo, hi) in enumerate(bins):
        if lo <= n <= hi:
            return i
    raise ValueError(n)


def bins_by_rule(sizes: list, minimum: int = BIN_MIN) -> tuple:
    """The rule of the bins: in order of size, the narrowest ranges of sizes that hold at least `minimum` of the
    given documents; what is left at the end, if it holds fewer, joins the last range, which is open above."""
    count = collections.Counter(sizes)
    out, lo, held = [], None, 0
    for n in range(1, max(count) + 1):
        lo = n if lo is None else lo
        held += count.get(n, 0)
        if held >= minimum:
            out.append((lo, n))
            lo, held = None, 0
    if not out:
        return ((1, 10 ** 9),)
    out[-1] = (out[-1][0], 10 ** 9)
    return tuple(out)


# ------------------------------------------------------------------------------------------------- the statistic
def chi2_r458(c1, c2) -> float:
    """R458's own chi_square_2xk on two lists of tokens (its pooling of thin cells included). It sums over a set, so
    its last digits vary from process to process: it is used to hold chi2_fast against, and nowhere else."""
    r458 = _load("r458_diachronic_axis")
    return r458.chi_square_2xk(collections.Counter(c1), collections.Counter(c2))[0]


def chi2_fast(e: list, tot: list, n_all: int) -> float:
    """The same statistic on a vector of early counts and the vector of column totals (every total above zero)."""
    n1 = sum(e)
    n2 = n_all - n1
    if n1 == 0 or n2 == 0:
        return 0.0
    x = 0.0
    po1 = po2 = 0
    for o1, col in zip(e, tot):
        e1 = n1 * col / n_all
        e2 = n2 * col / n_all
        if e1 >= 1.0 and e2 >= 1.0:
            o2 = col - o1
            x += (o1 - e1) ** 2 / e1 + (o2 - e2) ** 2 / e2
        else:
            po1 += o1
            po2 += col - o1
    if po1 + po2 > 0:
        col = po1 + po2
        e1 = n1 * col / n_all
        e2 = n2 * col / n_all
        if e1 > 0 and e2 > 0:
            x += (po1 - e1) ** 2 / e1 + (po2 - e2) ** 2 / e2
    return x


def tvd_fast(e: list, tot: list, n_all: int) -> float:
    """The total variation distance between the two mixes: half the sum of the absolute differences of shares."""
    n1 = sum(e)
    n2 = n_all - n1
    if n1 == 0 or n2 == 0:
        return 0.0
    return 0.5 * sum(abs(o1 / n1 - (col - o1) / n2) for o1, col in zip(e, tot))


def _vectors(early: list, late: list):
    """Token lists as sparse count vectors over the classes that occur, in sorted order: (classes, early vectors,
    late vectors, column totals, number of tokens)."""
    classes = sorted({t for d in early + late for t in d})
    idx = {c: i for i, c in enumerate(classes)}

    def vec(d):
        return tuple(sorted(collections.Counter(idx[t] for t in d).items()))

    ev, lv = [vec(d) for d in early], [vec(d) for d in late]
    tot = [0] * len(classes)
    for v in ev + lv:
        for i, k in v:
            tot[i] += k
    return classes, ev, lv, tot, sum(tot)


def _sum(vs: list, k: int) -> list:
    e = [0] * k
    for v in vs:
        for i, n in v:
            e[i] += n
    return e


def chi2_tokens(early: list, late: list) -> float:
    """The statistic of two lists of documents, summed in the sorted order of the classes."""
    classes, ev, _, tot, n_all = _vectors(early, late)
    return chi2_fast(_sum(ev, len(classes)), tot, n_all)


def mc_se(p: float, n: int) -> float:
    return math.sqrt(p * (1 - p) / n)


def call_of(p: float, n: int) -> str:
    """DIFFERENT, SAME, or NEAR_LINE when p lies at most NEAR_LINE_SE standard errors (taken at ALPHA) from ALPHA."""
    if abs(p - ALPHA) <= NEAR_LINE_SE * mc_se(ALPHA, n):
        return "NEAR_LINE"
    return "DIFFERENT" if p < ALPHA else "SAME"


# ---------------------------------------------------------------------------------------------------- the tests
def stratified_test(early: list, late: list, n_perm: int, seed: int, keep: bool = False, bins="registered") -> dict:
    """The permutation test. `early` and `late` are lists of token lists (one per document, none empty). The labels
    are permuted within the bins of document size: `bins` is 'registered' (BINS), a tuple of ranges, 'each size'
    (one bin per number of tokens) or None (no bins: the labels go over all documents, R458's kind).
    p = (1 + the permutations whose statistic is the observed one or more) / (1 + n_perm). With `keep`, the null's
    mean and 95th percentile are kept, and the total variation distance and the distance that weighs each document
    once are followed through the same permutations."""
    classes, ev, lv, tot, n_all = _vectors(early, late)
    k = len(classes)
    obs_e = _sum(ev, k)
    obs = chi2_fast(obs_e, tot, n_all)
    if bins == "registered":
        bins = BINS
    key = (lambda n: 0) if bins is None else (lambda n: n) if bins == "each size" else (lambda n: size_bin(n, bins))
    groups = collections.OrderedDict()                       # bin -> [vectors, number of early ones, shares]
    for is_early, vs, src in ((True, ev, early), (False, lv, late)):
        for v, d in zip(vs, src):
            g = groups.setdefault(key(len(d)), [[], 0, []])
            g[0].append(v)
            g[1] += 1 if is_early else 0
            g[2].append(tuple((i, c / len(d)) for i, c in v))
    fixed = [0] * k
    fixed_share = [0.0] * k
    free = []
    for b in sorted(groups):
        vs, ne, shares = groups[b]
        if ne == 0:
            continue
        if ne == len(vs):
            for v, sh in zip(vs, shares):
                for i, n in v:
                    fixed[i] += n
                for i, s in sh:
                    fixed_share[i] += s
        else:
            free.append((vs, ne, len(vs), shares))
    n_e, n_l = len(early), len(late)
    all_share = [0.0] * k
    for g in groups.values():
        for sh in g[2]:
            for i, s in sh:
                all_share[i] += s

    def doc_distance(es: list) -> float:
        return 0.5 * sum(abs(a / n_e - (t - a) / n_l) for a, t in zip(es, all_share))

    obs_share = [0.0] * k
    for d, v in zip(early, ev):
        for i, c in v:
            obs_share[i] += c / len(d)
    obs_tvd = tvd_fast(obs_e, tot, n_all)
    obs_doc = doc_distance(obs_share) if n_e and n_l else 0.0
    rng = random.Random(seed)
    sample = rng.sample
    ge = ge_doc = 0
    total = total_tvd = total_doc = 0.0
    kept = array("d") if keep else None
    kept_tvd = array("d") if keep else None
    for _ in range(n_perm):
        e = fixed[:]
        if keep:
            es = fixed_share[:]
            for vs, ne, n, shares in free:
                for j in sample(range(n), ne):
                    for i, c in vs[j]:
                        e[i] += c
                    for i, s in shares[j]:
                        es[i] += s
            dd = doc_distance(es)
            total_doc += dd
            if dd >= obs_doc - EPS:
                ge_doc += 1
            t = tvd_fast(e, tot, n_all)
            total_tvd += t
            kept_tvd.append(t)
        else:
            for vs, ne, n, _ in free:
                for j in sample(range(n), ne):
                    for i, c in vs[j]:
                        e[i] += c
        x = chi2_fast(e, tot, n_all)
        if x >= obs - EPS:
            ge += 1
        total += x
        if keep:
            kept.append(x)
    p = (ge + 1) / (n_perm + 1)
    out = {"chi2": obs, "tvd": obs_tvd, "p": p, "exceed": ge, "n_perm": n_perm, "seed": seed,
           "mc_se_at_p": mc_se(p, n_perm), "call": call_of(p, n_perm), "null_mean_chi2": total / n_perm,
           "early_documents": n_e, "late_documents": n_l, "early_tokens": sum(obs_e),
           "late_tokens": n_all - sum(obs_e), "classes": len(classes),
           "bins_that_vary": len(free), "log10_arrangements": sum(
               (math.lgamma(n + 1) - math.lgamma(ne + 1) - math.lgamma(n - ne + 1)) / math.log(10)
               for _, ne, n, _ in free)}
    if keep:
        s = sorted(kept)
        st = sorted(kept_tvd)
        out.update(null_q95_chi2=s[int(0.95 * (n_perm - 1))], null_mean_tvd=total_tvd / n_perm,
                   null_q95_tvd=st[int(0.95 * (n_perm - 1))],
                   by_document={"distance": obs_doc, "p": (ge_doc + 1) / (n_perm + 1), "exceed": ge_doc,
                                "null_mean": total_doc / n_perm})
    return out


def leave_one_out(early_docs: list, late: list, full_call: str, n_perm: int = N_LOO) -> dict:
    """The test with each early document left out in turn, and with each early find spot that holds more than one
    of these documents left out in turn (a find spot of one document is that document's row). The call is robust
    if every one of them gives it."""
    rows = []
    for i, d in enumerate(early_docs):
        rest = [x["tokens"] for j, x in enumerate(early_docs) if j != i]
        t = stratified_test(rest, late, n_perm, SEEDS["loo"] + i)
        rows.append({"left_out": d["id"], "kind": "document", "spot": d["spot"], "documents": 1,
                     "tokens": len(d["tokens"]), "chi2": t["chi2"], "p": t["p"], "exceed": t["exceed"],
                     "n_perm": n_perm, "seed": SEEDS["loo"] + i, "call": t["call"]})
    spots = collections.OrderedDict()
    for d in early_docs:
        spots.setdefault(d["spot"], []).append(d)
    for j, (spot, ds) in enumerate(spots.items()):
        if len(ds) < 2:
            continue
        rest = [x["tokens"] for x in early_docs if x["spot"] != spot]
        if not rest:
            rows.append({"left_out": spot, "kind": "find spot", "spot": spot, "documents": len(ds),
                         "tokens": sum(len(x["tokens"]) for x in ds), "chi2": 0.0, "p": 1.0, "exceed": n_perm,
                         "n_perm": n_perm, "seed": SEEDS["loo_spot"] + j, "call": "SAME"})
            continue
        t = stratified_test(rest, late, n_perm, SEEDS["loo_spot"] + j)
        rows.append({"left_out": spot, "kind": "find spot", "spot": spot, "documents": len(ds),
                     "tokens": sum(len(x["tokens"]) for x in ds), "chi2": t["chi2"], "p": t["p"],
                     "exceed": t["exceed"], "n_perm": n_perm, "seed": SEEDS["loo_spot"] + j, "call": t["call"]})
    turned = [r["left_out"] for r in rows if r["call"] != full_call]
    return {"rows": rows, "turned_by": turned, "robust": full_call != "NEAR_LINE" and not turned,
            "find_spots": {spot: [d["id"] for d in ds] for spot, ds in spots.items()}}


def thinned_null(early: list, late: list, n_draws: int, seed: int) -> dict:
    """Another null (reported): each early document is replaced by a late one drawn at random among those with at
    least as many tokens and cut down to the early document's number of tokens (the largest first; with no such
    donor left, the unused late document with the most tokens, whole); the rest of the late documents stand as the
    late stratum. p = (1 + the draws whose statistic is the observed one or more) / (1 + n_draws)."""
    classes, ev, lv, _, _ = _vectors(early, late)
    idx = {c: i for i, c in enumerate(classes)}
    k = len(classes)
    late_idx = [[idx[t] for t in d] for d in late]
    late_tot = _sum(lv, k)
    n_late = sum(late_tot)
    obs_e = _sum(ev, k)
    tot_obs = [a + b for a, b in zip(obs_e, late_tot)]
    obs = chi2_fast(obs_e, tot_obs, sum(tot_obs))
    profile = sorted((len(d) for d in early), reverse=True)
    order = sorted(range(len(late)), key=lambda j: (-len(late[j]), j))
    rng = random.Random(seed)
    ge = 0
    for _ in range(n_draws):
        used = set()
        e = [0] * k
        gone = [0] * k
        for c in profile:
            cands = [j for j in order if j not in used and len(late_idx[j]) >= c]
            if cands:
                j = rng.choice(cands)
                take = rng.sample(late_idx[j], c)
            else:
                j = next(j for j in order if j not in used)
                take = late_idx[j]
            used.add(j)
            for i in take:
                e[i] += 1
            for i in late_idx[j]:
                gone[i] += 1
        rest = [a - b for a, b in zip(late_tot, gone)]
        tot = [a + b for a, b in zip(e, rest)]
        live = [i for i in range(k) if tot[i] > 0]
        x = chi2_fast([e[i] for i in live], [tot[i] for i in live], sum(e) + n_late - sum(gone))
        if x >= obs - EPS:
            ge += 1
    p = (ge + 1) / (n_draws + 1)
    return {"chi2": obs, "p": p, "exceed": ge, "n_draws": n_draws, "seed": seed, "call": call_of(p, n_draws)}


# ------------------------------------------------------------------------------------------ the positive control
def planted(profile: list, ref: list, alt: list, f: float, rng: random.Random, largest: int = 0,
            exact: bool = False) -> dict:
    """One planted set in the world of two places of one date. `profile` holds the numbers of tokens of the real
    early documents, largest first. For each, the place is the alternative with probability f and the reference
    otherwise (with `largest` above zero: the alternative for that many largest documents and the reference for the
    rest, whatever f); the donor is drawn among that place's unused documents of the same size bin; with none,
    among those of the next larger bin that has one; with none larger, among those of the next smaller bin that has
    one; with the place used up, the other place. With `exact` the donor is drawn among the place's unused documents
    of exactly the number of tokens wanted, and by the order above only where the place has none. A donor with more
    tokens than wanted is cut down to that number at random, one with fewer is taken whole. The late stratum of the
    set is every document of the reference that gave nothing; 'alt_left' holds the documents of the alternative that
    gave nothing."""
    pools = {"ref": list(range(len(ref))), "alt": list(range(len(alt)))}
    src = {"ref": ref, "alt": alt}
    early, donors, from_alt, cut, short, other = [], [], 0, 0, 0, 0
    for slot, c in enumerate(profile):
        draw = rng.random()
        name = ("alt" if slot < largest else "ref") if largest else ("alt" if draw < f else "ref")
        b = size_bin(c)
        for attempt in (name, "ref" if name == "alt" else "alt"):
            pool, docs = pools[attempt], src[attempt]
            cands = [j for j in pool if len(docs[j]) == c] if exact else None
            if not cands:
                by_bin = collections.defaultdict(list)
                for j in pool:
                    by_bin[size_bin(len(docs[j]))].append(j)
                cands = None
                for x in ([b] + [x for x in sorted(by_bin) if x > b]
                          + [x for x in sorted(by_bin, reverse=True) if x < b]):
                    if by_bin.get(x):
                        cands = by_bin[x]
                        break
            if cands:
                break
        else:
            raise RuntimeError("both places are used up")
        if attempt != name:
            other += 1
        j = rng.choice(cands)
        pool.remove(j)
        doc = docs[j]
        if len(doc) > c:                                     # a larger donor, of the same bin or of a larger one
            doc = rng.sample(doc, c)
            cut += 1
        elif len(doc) < c:                                   # a smaller donor is taken whole
            short += 1
        early.append(list(doc))
        donors.append((attempt, j))
        from_alt += 1 if attempt == "alt" else 0
    return {"early": early, "late": [ref[j] for j in pools["ref"]], "alt_left": [alt[j] for j in pools["alt"]],
            "donors": donors, "from_alt": from_alt, "cut": cut, "short": short, "other_place": other}


def _plain_call(p: float) -> str:
    return "DIFFERENT" if p <= ALPHA else "SAME"


def spot_slots_of(early_docs: list) -> tuple:
    """The early documents in the order of the planted profile (largest first, equal sizes in the table's order),
    and for each find spot that holds more than one of them the places it takes in that order: (the order as
    indices into early_docs, [[slot, ...], ...] in the order in which the find spots first occur in the table)."""
    order = sorted(range(len(early_docs)), key=lambda i: (-len(early_docs[i]["tokens"]), i))
    slot = {i: s for s, i in enumerate(order)}
    spots = collections.OrderedDict()
    for i, d in enumerate(early_docs):
        spots.setdefault(d["spot"], []).append(slot[i])
    return order, [sorted(v) for v in spots.values() if len(v) > 1]


def rule_on_a_planted_set(pl: dict, p_full: float, n_pc: int, seed: int, spot_slots: list = ()) -> str:
    """The whole rule on one planted set, with the plain call of the planted tests (p of ALPHA or less): each
    planted early document left out in turn, and each find spot of the real early stratum left out by the places
    that its documents take in the profile (`spot_slots`): 'DIFFERENT and robust', 'SAME and robust' or 'turned'."""
    full = _plain_call(p_full)
    for i in range(len(pl["early"])):
        rest = pl["early"][:i] + pl["early"][i + 1:]
        if _plain_call(stratified_test(rest, pl["late"], n_pc, seed + i)["p"]) != full:
            return "turned"
    for j, slots in enumerate(spot_slots):
        rest = [d for i, d in enumerate(pl["early"]) if i not in slots]
        if rest and _plain_call(stratified_test(rest, pl["late"], n_pc, seed + 50 + j)["p"]) != full:
            return "turned"
    return f"{full} and robust"


def power_curve(profile: list, ref: list, alt: list, late_other: list = (), ref_ids: list = None,
                alt_ids: list = None, b_pc: int = B_PC, n_pc: int = N_PC, grid: tuple = F_GRID,
                rule_sets: int = RULE_SETS, largest: int = LARGEST, spot_slots: list = ()) -> dict:
    """The rejection rate of the test on planted sets, for each f of the grid, with what is reported beside it: at
    f = 0 R458's kind of test on the same sets; at f = 1 the test against the whole late stratum (the reference's
    and the alternative's unused documents and `late_other`), and the rate by the pair of donors of the two largest
    documents; at f = 0 and f = 1 the whole rule on the first `rule_sets` sets (each planted document left out, and
    each find spot of `spot_slots`); a second planted difference, the `largest` largest documents alone from the
    alternative; and planted nulls at the real sizes (every donor from the reference, of exactly the number of
    tokens wanted where the reference has such a document), with the whole rule on the first `rule_sets` of them.
    The planted statistics are kept for f = 0 and 1."""
    out = {"rows": [], "chi2": {}, "rule": {}}
    late_other = list(late_other)
    for fi, f in enumerate(grid):
        rng = random.Random(SEEDS["planted"] + fi)
        rej = rej_u = rej_w = 0
        stats, tokens = [], []
        tally = collections.Counter()
        pairs = collections.OrderedDict()
        rule = collections.Counter()
        for s in range(b_pc):
            pl = planted(profile, ref, alt, f, rng)
            t = stratified_test(pl["early"], pl["late"], n_pc, SEEDS["planted_test"] + 100_000 * fi + s)
            hit = t["p"] <= ALPHA
            rej += 1 if hit else 0
            stats.append(t["chi2"])
            tokens.append(sum(len(d) for d in pl["early"]))
            for key in ("from_alt", "cut", "short", "other_place"):
                tally[key] += pl[key]
            if f == 0.0:
                u = stratified_test(pl["early"], pl["late"], n_pc, SEEDS["unstratified_on_planted"] + s, bins=None)
                rej_u += 1 if u["p"] <= ALPHA else 0
            if f == 1.0:
                whole = pl["late"] + pl["alt_left"] + late_other
                rej_w += 1 if stratified_test(pl["early"], whole, n_pc,
                                              SEEDS["whole_late_test"] + s)["p"] <= ALPHA else 0
                if len(profile) >= 2:
                    ids = tuple((alt_ids if place == "alt" else ref_ids)[j] if (alt_ids and ref_ids) else f"{place} {j}"
                                for place, j in pl["donors"][:2])
                    cell = pairs.setdefault(ids, [0, 0])
                    cell[0] += 1
                    cell[1] += 1 if hit else 0
            if f in (0.0, 1.0) and s < rule_sets:
                rule[rule_on_a_planted_set(pl, t["p"], n_pc, SEEDS["rule"] + 1_000_000 * fi + 100 * s,
                                           spot_slots)] += 1
        row = {"f": f, "planted_sets": b_pc, "permutations_each": n_pc, "rejected": rej, "rate": rej / b_pc,
               "mc_se": mc_se(rej / b_pc, b_pc), "documents_from_the_alternative": tally["from_alt"],
               "donors_cut_down": tally["cut"], "donors_short": tally["short"],
               "donors_from_the_other_place": tally["other_place"],
               "planted_tokens": {"least": min(tokens), "mean": sum(tokens) / len(tokens), "most": max(tokens)}}
        if f == 0.0:
            row["unstratified_rejected"] = rej_u
            row["unstratified_rate"] = rej_u / b_pc
        if f == 1.0:
            row["against_the_whole_late_rejected"] = rej_w
            row["against_the_whole_late_rate"] = rej_w / b_pc
            row["by_pair_of_large_donors"] = [{"largest": a, "second": b, "sets": n, "rejected": k}
                                              for (a, b), (n, k) in sorted(pairs.items())]
        if f in (0.0, 1.0):
            out["chi2"][str(f)] = sorted(stats)
            n = sum(rule.values())
            out["rule"][str(f)] = {"sets": n, **{key: rule.get(key, 0) for key in
                                                 ("DIFFERENT and robust", "SAME and robust", "turned")}}
        out["rows"].append(row)
    rng = random.Random(SEEDS["planted_largest"])
    rej = 0
    for s in range(b_pc):
        pl = planted(profile, ref, alt, 0.0, rng, largest=largest)
        rej += 1 if stratified_test(pl["early"], pl["late"], n_pc, SEEDS["largest_test"] + s)["p"] <= ALPHA else 0
    out["largest_alone"] = {"largest": largest, "planted_sets": b_pc, "permutations_each": n_pc, "rejected": rej,
                            "rate": rej / b_pc, "mc_se": mc_se(rej / b_pc, b_pc)}
    # planted nulls at the real sizes: the level of the test, and the ends of the rule, at the real profile
    rng = random.Random(SEEDS["planted_exact"])
    rej = whole_profile = 0
    by_donor = collections.OrderedDict()
    rule = collections.Counter()
    for s in range(b_pc):
        pl = planted(profile, ref, alt, 0.0, rng, exact=True)
        t = stratified_test(pl["early"], pl["late"], n_pc, SEEDS["exact_test"] + s)
        hit = t["p"] <= ALPHA
        rej += 1 if hit else 0
        whole_profile += 1 if [len(d) for d in pl["early"]] == list(profile) else 0
        place, j = pl["donors"][0]
        cell = by_donor.setdefault(ref_ids[j] if (ref_ids and place == "ref") else f"{place} {j}", [0, 0])
        cell[0] += 1
        cell[1] += 1 if hit else 0
        if s < rule_sets:
            rule[rule_on_a_planted_set(pl, t["p"], n_pc, SEEDS["rule_exact"] + 100 * s, spot_slots)] += 1
    out["nulls_at_the_real_sizes"] = {
        "planted_sets": b_pc, "permutations_each": n_pc, "rejected": rej, "rate": rej / b_pc,
        "mc_se": mc_se(rej / b_pc, b_pc), "sets_with_the_whole_profile": whole_profile,
        "by_donor_of_the_largest": [{"donor": d, "sets": n, "rejected": k} for d, (n, k) in sorted(by_donor.items())],
        "the_whole_rule": {"sets": sum(rule.values()), **{key: rule.get(key, 0) for key in
                                                          ("DIFFERENT and robust", "SAME and robust", "turned")}}}
    return out


# ----------------------------------------------------------------------------------------------------- the verdict
READINGS = {
    "FLAT_WITHIN_POWER": (
        "Dated by find context, the test finds no difference between the commodity signs of the early and of the "
        "late documents of account, the call stands with any one early document or find spot left out, and ten "
        "documents of another place that differ from Haghia Triada's as Khania's do would have been told apart with "
        "the stated power. That is all that flat means here: a smaller difference is not excluded, nor one that "
        "sits in the two largest early documents alone, whose rate of detection is stated beside the power."),
    "DIFFERENCE_CONFOUNDED": (
        "Dated by find context, the early and the late documents of account differ in the commodity signs that the "
        "reader names, by more than documents of one size bin differ when the labels are shuffled, and the call "
        "stands with any one early document or find spot left out. No site holds both strata, so the difference "
        "cannot be given to time or to place: 'diachronically flat' is not supported, and a drift is not shown."),
    "NOT_DECIDABLE": (
        "The corpus does not decide the question, and neither flatness nor a difference can be claimed; the reasons "
        "are listed with the verdict. A call that turns when one document or one find spot is left out is what one "
        "odd document or room gives; it is what a difference in every document gives at this size unless it is "
        "very strong; and it is what no difference at all gives in a good share of cases, since the call is looked "
        "at twelve times more (the report gives that share for its planted nulls). The run cannot tell the three "
        "apart."),
    "INSTRUMENT_FAIL": (
        "A check of the instrument failed (its rejection rate on planted nulls, or its finding of the known "
        "difference between Khania and Haghia Triada). The targets are reported and carry no verdict, and nothing "
        "follows for the claim."),
}


def verdict_of(call: str, robust: bool, power_at_1: float, checks_pass: bool, turned_by: list) -> dict:
    """The verdict by the registered rule, with the reasons of a NOT_DECIDABLE."""
    if not checks_pass:
        return {"verdict": "INSTRUMENT_FAIL", "reasons": ["a check of the instrument failed"]}
    if call == "DIFFERENT" and robust:
        return {"verdict": "DIFFERENCE_CONFOUNDED", "reasons": []}
    if call == "SAME" and robust and power_at_1 >= POWER_MIN:
        return {"verdict": "FLAT_WITHIN_POWER", "reasons": []}
    reasons = []
    if call == "NEAR_LINE":
        reasons.append("the p lies within three Monte Carlo standard errors of the line")
    elif not robust:
        reasons.append("the call turns with this left out: " + "; ".join(turned_by))
    if call == "SAME" and power_at_1 < POWER_MIN:
        reasons.append(f"power at f = 1 is {power_at_1:.3f}, under {POWER_MIN}")
    return {"verdict": "NOT_DECIDABLE", "reasons": reasons}


# ----------------------------------------------------------------------------------------------------- the margins
def margins(docs: list) -> dict:
    """Features only: documents, documents with a commodity token and commodity tokens, by stratum and site and by
    stratum and period (a doubted period apart); the sizes of each stratum's documents with a token; the reader's
    reach (logogram tokens, those that the reader names, documents with a logogram and none named, named tokens
    written with a lost element); the early documents with a token by find spot. No token is tabulated by class."""
    by_site = collections.defaultdict(lambda: [0, 0, 0])
    by_period = collections.defaultdict(lambda: [0, 0, 0])
    profile = collections.defaultdict(collections.Counter)
    reach = {s: {"logogram_tokens": 0, "named_tokens": 0, "documents_with_a_logogram": 0,
                 "of_them_with_none_named": 0, "named_with_a_lost_element": 0} for s in (EARLY, LATE, OTHER, UNDATED)}
    for d in docs:
        n = len(d["tokens"])
        for cell in (by_site[(d["stratum"], d["site"])],
                     by_period[(d["stratum"], (d["period"] or "none") + ("?" if d["doubted"] else ""))]):
            cell[0] += 1
            cell[1] += 1 if n else 0
            cell[2] += n
        if n:
            profile[d["stratum"]][n] += 1
        r = reach[d["stratum"]]
        r["logogram_tokens"] += d["logograms"]
        r["named_tokens"] += n
        r["documents_with_a_logogram"] += 1 if d["logograms"] else 0
        r["of_them_with_none_named"] += 1 if d["logograms"] and not n else 0
        r["named_with_a_lost_element"] += d["lost_element"]
    total = {s: [sum(c[i] for (st, _), c in by_site.items() if st == s) for i in range(3)]
             for s in (EARLY, LATE, OTHER, UNDATED)}
    spots = collections.OrderedDict()
    for d in docs:
        if d["stratum"] == EARLY and d["tokens"]:
            cell = spots.setdefault(d["spot"], [0, 0])
            cell[0] += 1
            cell[1] += len(d["tokens"])
    late_sizes = [len(d["tokens"]) for d in docs if d["stratum"] == LATE and d["tokens"]]
    return {"total": total,
            "by_site": {s: {site: c for (st, site), c in sorted(by_site.items()) if st == s} for s in total},
            "by_period": {s: {p: c for (st, p), c in sorted(by_period.items()) if st == s} for s in total},
            "sizes": {s: {str(n): k for n, k in sorted(profile[s].items())} for s in total},
            "sizes_of_the_late_documents_by_site": {
                site: {str(n): k for n, k in sorted(collections.Counter(
                    len(d["tokens"]) for d in docs if d["stratum"] == LATE and d["tokens"]
                    and d["site"] == site).items())}
                for site in sorted({d["site"] for d in docs if d["stratum"] == LATE and d["tokens"]})},
            "bins_by_the_rule": [list(b) for b in bins_by_rule(late_sizes)] if late_sizes else [],
            "reach": reach, "early_find_spots": spots,
            "undated_with_tokens": {d["id"]: len(d["tokens"]) for d in docs
                                    if d["stratum"] == UNDATED and d["tokens"]},
            "sites_with_tokens_in_both_strata": sorted(
                {site for (st, site), c in by_site.items() if st == EARLY and c[2]}
                & {site for (st, site), c in by_site.items() if st == LATE and c[2]})}


def field_alone(layer: dict, rows: list) -> dict:
    """What the layer's own field `context` would give as the early stratum: the records of the table whose field
    names an early period, and their commodity tokens."""
    recs = [r["record"] for r in rows if r["layer_context"] in EARLY_PERIODS]
    return {"records": len(recs), "commodity_tokens": sum(len(commodity_tokens(layer[n])) for n in recs)}


def _bins_text(bins) -> str:
    return "; ".join(f"{lo}" if lo == hi else f"{lo} or more" if hi >= 10 ** 9 else f"{lo}-{hi}" for lo, hi in bins)


def write_margins(m: dict) -> None:
    w("MARGINS (documents | documents with a commodity token | commodity tokens)")
    for s in (EARLY, LATE, OTHER, UNDATED):
        t = m["total"][s]
        w(f"  {s:<8} {t[0]:>4} | {t[1]:>4} | {t[2]:>4}")
        w("    by site:   " + "; ".join(f"{k} {c[0]}|{c[1]}|{c[2]}" for k, c in
                                        sorted(m["by_site"][s].items(), key=lambda x: (-x[1][0], x[0]))))
        w("    by period: " + "; ".join(f"{k} {c[0]}|{c[1]}|{c[2]}" for k, c in
                                        sorted(m["by_period"][s].items(), key=lambda x: (-x[1][0], x[0]))))
        w("    documents by number of tokens: " + (", ".join(f"{n}: {k}" for n, k in m["sizes"][s].items()) or "-"))
        r = m["reach"][s]
        w(f"    the reader's reach: {r['named_tokens']} of {r['logogram_tokens']} logogram tokens are named; "
          f"{r['of_them_with_none_named']} of {r['documents_with_a_logogram']} documents with a logogram have none "
          f"named; {r['named_with_a_lost_element']} named tokens are written with a lost element")
    w("  LATE documents with a token by number of tokens, by site:")
    for site, sizes in m["sizes_of_the_late_documents_by_site"].items():
        w(f"    {site}: " + ", ".join(f"{n}: {k}" for n, k in sizes.items()))
    w(f"  bins by the rule (the narrowest ranges with at least {BIN_MIN} LATE documents): "
      + _bins_text([tuple(b) for b in m["bins_by_the_rule"]]))
    w("  EARLY documents with a token by find spot (documents, tokens): "
      + "; ".join(f"{k} {c[0]}, {c[1]}" for k, c in m["early_find_spots"].items()))
    w("  UNDATED documents with a token: " + ", ".join(f"{k} {n}" for k, n in m["undated_with_tokens"].items()))
    w("  sites with commodity tokens in both strata: " + (", ".join(m["sites_with_tokens_in_both_strata"]) or "none"))
    fa = m["by_the_layers_field_alone"]
    w(f"  by the layer's field alone the early stratum would be {fa['records']} records with "
      f"{fa['commodity_tokens']} commodity tokens")


# ---------------------------------------------------------------------------------------------------- the selftest
def _synthetic(rng: random.Random, n_docs: int, mix_small: dict, mix_large: dict, sizes: list) -> list:
    """Synthetic documents: a size from `sizes`, tokens from the mix of small documents (one or two tokens) or of
    large ones."""
    docs = []
    for _ in range(n_docs):
        n = rng.choice(sizes)
        mix = mix_small if n <= 2 else mix_large
        docs.append(rng.choices(list(mix), weights=list(mix.values()), k=n))
    return docs


def selftest(sets: int = 200, n_perm: int = 400) -> dict:
    """Synthetic checks; no corpus is read. (1) chi2_fast is R458's chi_square_2xk on random tables. (2) In a world
    where small documents have another mix than large ones and the two strata are drawn alike, except that the
    early stratum holds small documents alone, the stratified test keeps its size and the unstratified one does not.
    (3) With another mix planted in the early stratum the stratified test finds it. (4) planted() keeps the
    profile's bins and never gives a document more tokens than wanted, uses no donor twice, leaves no donor in the
    late stratum, takes the reference alone at f = 0 and the alternative alone at f = 1, with `largest` the
    largest documents alone from the alternative, and with `exact` donors of exactly the sizes wanted. (5) The rule
    of the bins on a made-up list of sizes."""
    rng = random.Random(SEEDS["selftest"])
    worst = 0.0
    for _ in range(300):
        k = rng.randint(2, 9)
        a = [rng.randint(0, 6) for _ in range(k)]
        b = [rng.randint(0, 40) for _ in range(k)]
        ta = [f"c{i}" for i, n in enumerate(a) for _ in range(n)]
        tb = [f"c{i}" for i, n in enumerate(b) for _ in range(n)]
        if not ta or not tb:
            continue
        cols = [(x, x + y) for x, y in zip(a, b) if x + y]
        fast = chi2_fast([x for x, _ in cols], [t for _, t in cols], sum(t for _, t in cols))
        worst = max(worst, abs(fast - chi2_r458(ta, tb)))
    small = {"GRA": 1, "VIN": 1, "OLE": 6}
    large = {"GRA": 6, "VIN": 3, "OLE": 1}
    other = {"HIDE": 6, "GRA": 1, "OLE": 1}
    rates = collections.Counter()
    for s in range(sets):
        late = _synthetic(rng, 80, small, large, [1, 1, 1, 2, 3, 4, 6, 8, 10])
        early = _synthetic(rng, 10, small, large, [1, 1, 1, 1, 2])
        alt = _synthetic(rng, 10, other, other, [1, 1, 1, 1, 2])
        rates["stratified_null"] += stratified_test(early, late, n_perm, 1000 + s)["p"] <= ALPHA
        rates["unstratified_null"] += stratified_test(early, late, n_perm, 2000 + s, bins=None)["p"] <= ALPHA
        rates["stratified_alt"] += stratified_test(alt, late, n_perm, 3000 + s)["p"] <= ALPHA
    ref = [[f"r{j}"] * n for j, n in enumerate([1, 1, 2, 3, 4, 7] * 10)]
    alt = [[f"a{j}"] * n for j, n in enumerate([1, 1, 2, 3, 4, 7] * 5)]
    profile = [7, 4, 1, 1, 1, 1]
    ok = True
    for f in (0.0, 1.0):
        for _ in range(50):
            pl = planted(profile, ref, alt, f, rng)
            names = [d[0] for d in pl["early"]]
            ok &= all(len(d) <= c for d, c in zip(pl["early"], profile))         # never more tokens than wanted
            ok &= [size_bin(len(d)) for d in pl["early"]] == [size_bin(c) for c in profile]
            ok &= len(set(names)) == len(names)                                   # no donor twice
            ok &= all(n[0] == ("a" if f == 1.0 else "r") for n in names)
            ok &= not set(names) & {d[0] for d in pl["late"]}                      # a donor is not left as late
            ok &= len(pl["late"]) == len(ref) - (0 if f == 1.0 else len(profile))
    two = planted(profile, ref, alt, 0.0, rng, largest=2)
    ok &= [d[0][0] for d in two["early"]] == ["a", "a", "r", "r", "r", "r"]
    same = planted(profile, ref, alt, 0.0, rng, exact=True)
    ok &= [len(d) for d in same["early"]] == profile and same["cut"] == 0 and same["short"] == 0
    ok &= bins_by_rule([1] * 20 + [2] * 15 + [3] * 9 + [4] * 6 + [5] * 14 + [6] * 1 + [9] * 3, 15) == \
        ((1, 1), (2, 2), (3, 4), (5, 10 ** 9))
    return {"sets": sets, "permutations": n_perm, "chi2_worst_difference": worst,
            "stratified_rate_at_null": rates["stratified_null"] / sets,
            "unstratified_rate_at_null": rates["unstratified_null"] / sets,
            "stratified_rate_at_alternative": rates["stratified_alt"] / sets, "planted_ok": bool(ok),
            "bound_at_null": ALPHA + 3.0 * mc_se(ALPHA, sets)}


# -------------------------------------------------------------------------------------------------------- the run
def check_pins(registered: bool) -> None:
    """The inputs against their pins; the registration too when the registered run is to start."""
    if sha256(LAYER) != LAYER_SHA256:
        raise SystemExit("the current corpus is not the layer that the design was registered on")
    for name, path in (("dating", DATING), ("dating_script", DATING_SCRIPT), ("r458_script", R458_SCRIPT)):
        if PINS[name] and text_sha(path) != PINS[name]:
            raise SystemExit(f"{path.relative_to(ROOT).as_posix()} is not the pinned text")
    if registered:
        if not all(PINS.values()):
            raise SystemExit("a pin is empty: the design is not registered, and the registered run does not start")
        if text_sha(REGISTRATION) != PINS["registration"]:
            raise SystemExit("the registration is not the pinned text: the registered run does not start")


def load_inputs(registered: bool = False) -> tuple:
    check_pins(registered)
    dating = _load("r744_dating_table")
    layer = json.loads(LAYER.read_text(encoding="utf-8"))
    return layer, dating.read_table(DATING)


def check_bins(late_sizes: list) -> None:
    """The registered bins, and those of the arm with the larger number, must be what the rule gives on the sizes
    of the late documents with a token."""
    if bins_by_rule(late_sizes, BIN_MIN) != BINS or bins_by_rule(late_sizes, WIDE_MIN) != WIDE_BINS:
        raise SystemExit("the registered bins are not what the rule gives on the late stratum")


def bearing(docs: list, stratum: str, pred=lambda d: True) -> list:
    return [d for d in docs if d["stratum"] == stratum and d["tokens"] and pred(d)]


def arm_docs(docs: list, arm: str) -> tuple:
    """(the early documents with a token, the late ones, the bins) of an arm."""
    if arm == "no doubted dates":
        return (bearing(docs, EARLY, lambda d: not d["doubted"]), bearing(docs, LATE, lambda d: not d["doubted"]),
                "registered")
    if arm == "MM II alone":
        return bearing(docs, EARLY, lambda d: d["period"] in ("MMII", "MMIIA", "MMIIB")), bearing(docs, LATE), \
            "registered"
    if arm == "MM III alone":
        return bearing(docs, EARLY, lambda d: d["period"] in ("MMIII", "MMIIIA", "MMIIIB")), bearing(docs, LATE), \
            "registered"
    if arm == "MM II early; MM III and LM I late":
        return (bearing(docs, EARLY, lambda d: d["period"] in ("MMII", "MMIIA", "MMIIB")),
                bearing(docs, EARLY, lambda d: d["period"] in ("MMIII", "MMIIIA", "MMIIIB")) + bearing(docs, LATE),
                "registered")
    if arm == "late = Haghia Triada alone":
        return bearing(docs, EARLY), bearing(docs, LATE, lambda d: d["site"] == REFERENCE_SITE), "registered"
    if arm == "the first bins (1; 2; 3; 4-5; 6-8; 9 or more)":
        return bearing(docs, EARLY), bearing(docs, LATE), FIRST_BINS
    if arm == "one size per bin":
        return bearing(docs, EARLY), bearing(docs, LATE), "each size"
    if arm == "the rule of the bins at 20 (1; 2; 3-4; 5 or more)":
        return bearing(docs, EARLY), bearing(docs, LATE), WIDE_BINS
    raise ValueError(arm)


def mix(ds: list) -> dict:
    c = collections.Counter(t for d in ds for t in d["tokens"])
    return dict(sorted(c.items(), key=lambda x: (-x[1], x[0])))


def main(argv: list) -> dict:
    if "--selftest" in argv:
        st = selftest()
        print(json.dumps(st, indent=1))
        return st
    layer, rows = load_inputs(registered="--margins" not in argv)
    docs = documents(layer, rows)
    m = margins(docs)
    m["by_the_layers_field_alone"] = field_alone(layer, rows)
    if "--margins" in argv:
        write_margins(m)
        print("\n".join(_out))
        return m

    early_docs, late_docs = bearing(docs, EARLY), bearing(docs, LATE)
    early, late = [d["tokens"] for d in early_docs], [d["tokens"] for d in late_docs]
    check_bins([len(d) for d in late])
    k1 = stratified_test(early, late, N_MAIN, SEEDS["main"], keep=True)
    if abs(k1["chi2"] - chi2_r458([t for d in early for t in d], [t for d in late for t in d])) > 1e-6:
        raise SystemExit("the statistic is not R458's on the observed table")
    loo = leave_one_out(early_docs, late, k1["call"])

    ref_docs = [d for d in late_docs if d["site"] == REFERENCE_SITE]
    alt_docs = [d for d in late_docs if d["site"] == ALTERNATIVE_SITE]
    ref, alt = [d["tokens"] for d in ref_docs], [d["tokens"] for d in alt_docs]
    late_other = [d["tokens"] for d in late_docs if d["site"] not in (REFERENCE_SITE, ALTERNATIVE_SITE)]
    order, spot_slots = spot_slots_of(early_docs)
    profile = [len(early_docs[i]["tokens"]) for i in order]
    full = stratified_test(alt, ref, N_FULL, SEEDS["full"])
    pc = power_curve(profile, ref, alt, late_other, [d["id"] for d in ref_docs], [d["id"] for d in alt_docs],
                     spot_slots=spot_slots)
    rate0 = pc["rows"][0]["rate"]
    power1 = pc["rows"][-1]["rate"]
    checks = {"size": {"rate_at_f0": rate0, "at_most": SIZE_GATE, "passes": rate0 <= SIZE_GATE},
              "full": {"p": full["p"], "exceed": full["exceed"], "n_perm": full["n_perm"], "seed": full["seed"],
                       "chi2": full["chi2"], "at_most": FULL_GATE, "passes": full["p"] <= FULL_GATE,
                       "documents": [len(alt), len(ref)], "tokens": [full["early_tokens"], full["late_tokens"]]}}
    checks_pass = checks["size"]["passes"] and checks["full"]["passes"]
    v = verdict_of(k1["call"], loo["robust"], power1, checks_pass, loo["turned_by"])

    # reported, with no weight
    thin = thinned_null(early, late, N_THIN, SEEDS["thin"])
    label = stratified_test(early, late, N_LABEL, SEEDS["label"], bins=None)
    t_ht = chi2_tokens(early, ref)
    where = {"chi2_early_against_reference": t_ht,
             "share_of_planted_nulls_at_or_above": sum(1 for x in pc["chi2"]["0.0"] if x >= t_ht - EPS) / B_PC,
             "share_of_planted_f1_at_or_below": sum(1 for x in pc["chi2"]["1.0"] if x <= t_ht + EPS) / B_PC,
             "planted_null_median": pc["chi2"]["0.0"][B_PC // 2], "planted_f1_median": pc["chi2"]["1.0"][B_PC // 2]}
    arms = []
    for i, arm in enumerate(ARMS):
        e, l, bins = arm_docs(docs, arm)
        row = {"arm": arm, "early_documents": len(e), "late_documents": len(l),
               "early_tokens": sum(len(d["tokens"]) for d in e), "late_tokens": sum(len(d["tokens"]) for d in l)}
        if e and l:
            t = stratified_test([d["tokens"] for d in e], [d["tokens"] for d in l], N_ARM, SEEDS["arm"] + i,
                                bins=bins)
            row.update(chi2=t["chi2"], tvd=t["tvd"], p=t["p"], exceed=t["exceed"], n_perm=t["n_perm"],
                       seed=t["seed"], call=t["call"])
        arms.append(row)

    report = {
        "round": "R744", "registration": {"file": REGISTRATION.relative_to(ROOT).as_posix(),
                                          "text_sha256": PINS["registration"]},
        "inputs": {"layer_sha256": LAYER_SHA256, "dating_text_sha256": PINS["dating"],
                   "dating_script_text_sha256": PINS["dating_script"], "r458_script_text_sha256": PINS["r458_script"]},
        "constants": {"alpha": ALPHA, "bins": [list(b) for b in BINS], "bin_min": BIN_MIN,
                      "wide_bins": [list(b) for b in WIDE_BINS], "wide_min": WIDE_MIN, "n_main": N_MAIN,
                      "n_loo": N_LOO, "n_arm": N_ARM, "n_full": N_FULL, "n_thin": N_THIN, "n_label": N_LABEL,
                      "f_grid": list(F_GRID), "b_pc": B_PC, "n_pc": N_PC, "rule_sets": RULE_SETS, "largest": LARGEST,
                      "power_min": POWER_MIN, "size_gate": SIZE_GATE, "full_gate": FULL_GATE, "seeds": SEEDS},
        "margins": m,
        "early": {"documents": [{"id": d["id"], "site": d["site"], "period": d["period"], "doubted": d["doubted"],
                                 "spot": d["spot"], "tokens": d["tokens"]} for d in early_docs],
                  "mix": mix(early_docs)},
        "late": {"documents": len(late_docs), "mix": mix(late_docs),
                 "mix_by_site": {s: mix([d for d in late_docs if d["site"] == s])
                                 for s in sorted({d["site"] for d in late_docs})}},
        "test": k1, "leave_one_out": loo, "checks": checks,
        "positive_control": {"reference": REFERENCE_SITE, "alternative": ALTERNATIVE_SITE, "profile": profile,
                             "profile_documents": [early_docs[i]["id"] for i in order],
                             "places_of_the_find_spots": spot_slots,
                             "reference_documents": len(ref), "alternative_documents": len(alt),
                             "rows": pc["rows"], "power_at_f1": power1, "largest_alone": pc["largest_alone"],
                             "the_whole_rule": pc["rule"],
                             "nulls_at_the_real_sizes": pc["nulls_at_the_real_sizes"]},
        "verdict": v["verdict"], "reasons": v["reasons"], "reading": READINGS[v["verdict"]],
        "reported": {"thinned_donor_null": thin, "unstratified_label_permutation": {
            x: label[x] for x in ("chi2", "p", "exceed", "n_perm", "seed", "call")},
            "where_the_statistic_stands": where, "arms": arms},
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    write_results(report)
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(_out))
    return report


def write_results(r: dict) -> None:
    t, loo, pc, g = r["test"], r["leave_one_out"], r["positive_control"], r["checks"]
    w("R744 -- THE COMMODITY MIX BY DATE")
    w("=" * 100)
    w(f"registration {r['registration']['file']} (text sha256 {r['registration']['text_sha256'][:16]}); layer "
      f"{r['inputs']['layer_sha256'][:16]}; dating table {r['inputs']['dating_text_sha256'][:16]}")
    w()
    write_margins(r["margins"])
    w()
    w("THE EARLY DOCUMENTS WITH A COMMODITY TOKEN")
    for d in r["early"]["documents"]:
        w(f"  {d['id']:<8} {d['period']}{'?' if d['doubted'] else '':<2} {d['spot']:<34} {' '.join(d['tokens'])}")
    w("  early mix: " + ", ".join(f"{k} {n}" for k, n in r["early"]["mix"].items()))
    w("  late mix:  " + ", ".join(f"{k} {n}" for k, n in r["late"]["mix"].items()))
    for s, mx in r["late"]["mix_by_site"].items():
        w(f"    {s}: " + ", ".join(f"{k} {n}" for k, n in mx.items()))
    w()
    w(f"THE TEST (labels permuted within the bins of document size: {_bins_text(BINS)})")
    w(f"  chi2 = {t['chi2']:.2f} (null mean {t['null_mean_chi2']:.2f}, null 95th percentile {t['null_q95_chi2']:.2f}); "
      f"p = {t['p']:.6f} ({t['exceed']} of {t['n_perm']}; Monte Carlo standard error {t['mc_se_at_p']:.6f})")
    w(f"  early {t['early_documents']} documents, {t['early_tokens']} tokens; late {t['late_documents']} documents, "
      f"{t['late_tokens']} tokens; {t['classes']} commodity classes; {t['bins_that_vary']} bins vary, "
      f"10^{t['log10_arrangements']:.1f} arrangements")
    w(f"  total variation distance {t['tvd']:.3f} (null mean {t['null_mean_tvd']:.3f}, null 95th percentile "
      f"{t['null_q95_tvd']:.3f})")
    bd = t["by_document"]
    w(f"  each document weighed once: distance {bd['distance']:.3f} (null mean {bd['null_mean']:.3f}), "
      f"p = {bd['p']:.6f} (reported; no weight)")
    w(f"  call: {t['call']}")
    w()
    w("EACH EARLY DOCUMENT AND EACH EARLY FIND SPOT LEFT OUT")
    for row in loo["rows"]:
        w(f"  without {row['kind']} {row['left_out']} ({row['documents']} documents, {row['tokens']} tokens): "
          f"chi2 = {row['chi2']:.2f}, p = {row['p']:.6f}, {row['call']}")
    w(f"  robust: {loo['robust']}" + (f" (turned by {'; '.join(loo['turned_by'])})" if loo["turned_by"] else ""))
    w()
    w(f"THE POSITIVE CONTROL ({pc['alternative']} planted into {pc['reference']}; profile {pc['profile']}; "
      f"{pc['alternative_documents']} and {pc['reference_documents']} documents)")
    for row in pc["rows"]:
        extra = ""
        if "unstratified_rate" in row:
            extra += f"; the unstratified test rejects {row['unstratified_rate']:.4f}"
        if "against_the_whole_late_rate" in row:
            extra += f"; against the whole late stratum {row['against_the_whole_late_rate']:.4f}"
        pt = row["planted_tokens"]
        w(f"  f = {row['f']:<4} rejected {row['rejected']:>4} of {row['planted_sets']} = {row['rate']:.4f} "
          f"(standard error {row['mc_se']:.4f}); from the alternative {row['documents_from_the_alternative']}, "
          f"cut down {row['donors_cut_down']}, short {row['donors_short']}, other place "
          f"{row['donors_from_the_other_place']}; planted tokens {pt['least']} to {pt['most']}, mean "
          f"{pt['mean']:.1f}{extra}")
    for row in pc["rows"][-1].get("by_pair_of_large_donors", []):
        w(f"    f = 1, the two largest from {row['largest']} and {row['second']}: {row['rejected']} of {row['sets']}")
    la = pc["largest_alone"]
    w(f"  the {la['largest']} largest alone from the alternative: rejected {la['rejected']} of {la['planted_sets']} = "
      f"{la['rate']:.4f} (standard error {la['mc_se']:.4f})")
    w("  the profile's documents, largest first: " + ", ".join(pc["profile_documents"])
      + "; the places of the find spots in it, from 0: "
      + "; ".join(", ".join(str(i) for i in s) for s in pc["places_of_the_find_spots"]))
    for f, row in pc["the_whole_rule"].items():
        w(f"  the whole rule (each planted document and each find spot left out) on the first {row['sets']} sets "
          f"of f = {f}: DIFFERENT and robust {row['DIFFERENT and robust']}, SAME and robust "
          f"{row['SAME and robust']}, turned {row['turned']}")
    ex = pc["nulls_at_the_real_sizes"]
    w(f"  planted nulls at the real sizes (every donor from {pc['reference']}, of exactly the number of tokens "
      f"wanted): rejected {ex['rejected']} of {ex['planted_sets']} = {ex['rate']:.4f} (standard error "
      f"{ex['mc_se']:.4f}); {ex['sets_with_the_whole_profile']} sets have the whole profile; by the donor of the "
      "largest: " + ", ".join(f"{x['donor']} {x['rejected']} of {x['sets']}" for x in ex["by_donor_of_the_largest"]))
    row = ex["the_whole_rule"]
    w(f"    the whole rule on the first {row['sets']} of them: DIFFERENT and robust {row['DIFFERENT and robust']}, "
      f"SAME and robust {row['SAME and robust']}, turned {row['turned']}")
    w(f"  check, size: rate at f = 0 {g['size']['rate_at_f0']:.4f}, at most {g['size']['at_most']:.4f}: "
      f"{'passes' if g['size']['passes'] else 'FAILS'}")
    w(f"  check, the known difference at full size: chi2 = {g['full']['chi2']:.2f}, p = {g['full']['p']:.6f}, at most "
      f"{g['full']['at_most']}: {'passes' if g['full']['passes'] else 'FAILS'}")
    w(f"  power at f = 1: {pc['power_at_f1']:.4f} (wanted {POWER_MIN})")
    w()
    w(f"VERDICT: {r['verdict']}" + (" -- " + "; ".join(r["reasons"]) if r["reasons"] else ""))
    w("  " + r["reading"])
    w()
    rep = r["reported"]
    w("REPORTED, WITH NO WEIGHT IN THE VERDICT")
    w(f"  donors cut down to the early sizes: p = {rep['thinned_donor_null']['p']:.5f} "
      f"({rep['thinned_donor_null']['n_draws']} draws), {rep['thinned_donor_null']['call']}")
    u = rep["unstratified_label_permutation"]
    w(f"  labels permuted over all documents (R458's kind): p = {u['p']:.5f} ({u['n_perm']}), {u['call']}")
    ws = rep["where_the_statistic_stands"]
    w(f"  early against {pc['reference']} alone: chi2 = {ws['chi2_early_against_reference']:.2f}; planted nulls at "
      f"or above it {ws['share_of_planted_nulls_at_or_above']:.4f} (median {ws['planted_null_median']:.2f}); planted "
      f"sets of f = 1 at or below it {ws['share_of_planted_f1_at_or_below']:.4f} (median "
      f"{ws['planted_f1_median']:.2f})")
    for a in rep["arms"]:
        tail = (f"chi2 = {a['chi2']:.2f}, tvd {a['tvd']:.3f}, p = {a['p']:.5f}, {a['call']}" if "p" in a
                else "no test (a stratum is empty)")
        w(f"  arm, {a['arm']}: early {a['early_documents']} documents / {a['early_tokens']} tokens, late "
          f"{a['late_documents']} / {a['late_tokens']}: {tail}")


if __name__ == "__main__":
    main(sys.argv[1:])
