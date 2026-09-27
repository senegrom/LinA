"""
R720 -- SCRIBAL HANDS FROM SigLA'S SIGN DRAWINGS (new object; design fixed before any similarity was looked at)
============================================================================================================

Question. Do the individual sign drawings in SigLA carry the hand that wrote them, so that tablets written by one
scribe look alike? This is the reevaluation's untried item E (palaeographic scribe clustering). The scribe
attributions in the corpus (GORILA / Schoep's hands, the `scribe` field) are the reference.

Data. reports/r720/scribe_doc_similarity.json, written by tools/signreader/scribe_hands.py from SigLA's drawings
(CC BY-NC-SA 4.0; the drawings stay local). It covers the 103 documents with at least 15 identified signs. Two
documents are compared only on the sign classes both contain; each sign's embedding has its sign's mean removed.
  primary    sim      mean cosine of class-centred VGG19 features over shared sign classes;
  secondary  sim_iou  mean silhouette overlap over shared sign classes.
A pair is usable when the two documents share at least MIN_SHARED sign classes.

Tests.
  T0 positive control (same object). Pairs of faces of one tablet against pairs of documents at the same site by
     different attributed scribes. AUC, with a 95% interval from resampling tablets (BOOT draws). Passes when the
     interval's lower bound exceeds 0.5.
  T1 hands (the question). Pairs of attributed documents at the same site on different tablets: same scribe against
     different scribes. AUC; the null shuffles the scribe labels among the attributed tablets within each site,
     keeping a tablet's faces together (PERMS shuffles).
  T2 attribution (exploratory). Leave one tablet out and rank the other hands at its site by mean similarity; top-1
     accuracy against the same shuffles.
  T3 leads (post hoc, only if T1 passes). For each unattributed document, the nearest hand at its site and the
     margin over the next.
Verdict: HANDS_DETECTED if T0 passes and T1 p < 0.05; HANDS_NOT_DETECTED if T0 passes and T1 does not;
CONTROL_FAILS if T0 fails. Secondary, reported but not in the verdict: T1 on sim_iou, and T1 at MIN_SHARED = 5.
Claim ceiling. The attributions are themselves palaeographic, so agreement validates the method against the
epigraphers' hands; it is not independent proof of them. Scribe, deposit and drawing session partly coincide.
Standard library only; seeded, deterministic.
"""
from __future__ import annotations

import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SIM_JSON = ROOT / "reports" / "r720" / "scribe_doc_similarity.json"
OUT_JSON = ROOT / "reports" / "r720" / "scribe_hands.json"
OUT_RESULTS = ROOT / "analysis" / "r720_scribe_hands_results.txt"
SEED, PERMS, BOOT, MIN_SHARED, ALPHA = 720, 10_000, 2_000, 3, 0.05

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


def auc(pos: list[float], neg: list[float], wpos=None, wneg=None) -> float:
    """P(a positive pair is more similar than a negative one), ties counted half; optional pair weights."""
    wpos = wpos or [1.0] * len(pos)
    wneg = wneg or [1.0] * len(neg)
    items = sorted([(s, 1, x) for s, x in zip(pos, wpos)] + [(s, 0, x) for s, x in zip(neg, wneg)])
    below_neg, total, i = 0.0, 0.0, 0
    while i < len(items):
        j = i
        while j < len(items) and items[j][0] == items[i][0]:
            j += 1
        grp_neg = sum(x for _, lab, x in items[i:j] if lab == 0)
        for _, lab, x in items[i:j]:
            if lab == 1:
                total += x * (below_neg + 0.5 * grp_neg)
        below_neg += grp_neg
        i = j
    return total / (sum(wpos) * sum(wneg))


def load(key: str, min_shared: int):
    d = json.loads(SIM_JSON.read_text(encoding="utf-8"))
    docs, info, sim, shared = d["docs"], d["info"], d[key], d["shared"]
    pairs = []
    for a in range(len(docs)):
        for b in range(a + 1, len(docs)):
            if sim[a][b] is None or shared[a][b] < min_shared:
                continue
            pairs.append((docs[a], docs[b], sim[a][b]))
    return d, info, pairs


def tablet_labels(info: dict) -> dict[str, str]:
    """Attributed tablets and their hand (a tablet whose faces disagree is left out)."""
    lab = defaultdict(set)
    for doc, v in info.items():
        if v["scribe"]:
            lab[v["tablet"]].add(v["scribe"])
    return {t: next(iter(s)) for t, s in lab.items() if len(s) == 1}


def t1_sets(info, pairs, labels):
    pos, neg = [], []
    for a, b, s in pairs:
        ta, tb = info[a]["tablet"], info[b]["tablet"]
        if ta == tb or info[a]["site"] != info[b]["site"] or ta not in labels or tb not in labels:
            continue
        (pos if labels[ta] == labels[tb] else neg).append(s)
    return pos, neg


def shuffled(labels: dict[str, str], info: dict, rng: random.Random) -> dict[str, str]:
    site_of = {v["tablet"]: v["site"] for v in info.values()}
    by_site = defaultdict(list)
    for t in labels:
        by_site[site_of[t]].append(t)
    out = {}
    for site, ts in by_site.items():
        vals = [labels[t] for t in ts]
        rng.shuffle(vals)
        out.update(zip(ts, vals))
    return out


def t1(info, pairs, labels, rng) -> dict:
    pos, neg = t1_sets(info, pairs, labels)
    obs = auc(pos, neg)
    ge = sum(1 for _ in range(PERMS) if auc(*t1_sets(info, pairs, shuffled(labels, info, rng))) >= obs)
    return {"auc": obs, "p": (1 + ge) / (1 + PERMS), "n_same": len(pos), "n_diff": len(neg)}


def t0(info, pairs, labels, rng) -> dict:
    pos, neg = [], []
    for a, b, s in pairs:
        ta, tb = info[a]["tablet"], info[b]["tablet"]
        if ta == tb:
            pos.append((ta, tb, s))
        elif info[a]["site"] == info[b]["site"] and ta in labels and tb in labels and labels[ta] != labels[tb]:
            neg.append((ta, tb, s))
    obs = auc([s for *_, s in pos], [s for *_, s in neg])
    tablets = sorted({t for ta, tb, _ in pos + neg for t in (ta, tb)})
    boots = []
    for _ in range(BOOT):
        mult = defaultdict(int)
        for t in rng.choices(tablets, k=len(tablets)):
            mult[t] += 1
        wp = [mult[ta] for ta, _, _ in pos]
        wn = [mult[ta] * mult[tb] for ta, tb, _ in neg]
        if sum(wp) and sum(wn):
            boots.append(auc([s for *_, s in pos], [s for *_, s in neg], wp, wn))
    boots.sort()
    lo, hi = boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots)) - 1]
    return {"auc": obs, "ci95": [lo, hi], "n_same_tablet": len(pos), "n_diff_scribe": len(neg), "passes": lo > 0.5}


def mean_sim_to(doc_set, other_set, simd):
    vals = [simd[(a, b)] for a in doc_set for b in other_set if (a, b) in simd]
    return sum(vals) / len(vals) if vals else None


def t2(info, pairs, labels, rng) -> dict:
    simd = {}
    for a, b, s in pairs:
        simd[(a, b)] = simd[(b, a)] = s
    docs_of = defaultdict(list)
    for doc, v in info.items():
        docs_of[v["tablet"]].append(doc)

    def accuracy(lab):
        hits = tried = 0
        for t, hand in lab.items():
            site = info[docs_of[t][0]]["site"]
            others = defaultdict(list)
            for u, h in lab.items():
                if u != t and info[docs_of[u][0]]["site"] == site:
                    others[h].extend(docs_of[u])
            if len(others.get(hand, [])) == 0 or len(others) < 2:
                continue
            scores = {h: mean_sim_to(docs_of[t], ds, simd) for h, ds in others.items()}
            scores = {h: s for h, s in scores.items() if s is not None}
            if hand not in scores or len(scores) < 2:
                continue
            tried += 1
            hits += max(scores, key=lambda h: (scores[h], h)) == hand
        return hits, tried

    hits, tried = accuracy(labels)
    ge = sum(1 for _ in range(PERMS // 10) if accuracy(shuffled(labels, info, rng))[0] >= hits)
    return {"top1": hits, "tried": tried, "p": (1 + ge) / (1 + PERMS // 10)}


def t3(info, pairs, labels) -> list[dict]:
    simd = {}
    for a, b, s in pairs:
        simd[(a, b)] = simd[(b, a)] = s
    docs_of = defaultdict(list)
    for doc, v in info.items():
        docs_of[v["tablet"]].append(doc)
    leads = []
    for doc, v in sorted(info.items()):
        if v["scribe"] or v["tablet"] in labels:
            continue
        hands = defaultdict(list)
        for t, h in labels.items():
            if info[docs_of[t][0]]["site"] == v["site"]:
                hands[h].extend(docs_of[t])
        scores = {h: mean_sim_to([doc], ds, simd) for h, ds in hands.items()}
        scores = sorted(((s, h) for h, s in scores.items() if s is not None), reverse=True)
        if len(scores) >= 2:
            leads.append({"doc": doc, "site": v["site"], "nearest": scores[0][1], "sim": round(scores[0][0], 4),
                          "next": scores[1][1], "margin": round(scores[0][0] - scores[1][0], 4)})
    return sorted(leads, key=lambda r: -r["margin"])


def main() -> dict:
    rng = random.Random(SEED)
    d, info, pairs = load("sim", MIN_SHARED)
    labels = tablet_labels(info)
    w("=" * 78)
    w("R720 -- SCRIBAL HANDS FROM SigLA'S SIGN DRAWINGS")
    w("=" * 78)
    hands = defaultdict(list)
    for t, h in labels.items():
        hands[h].append(t)
    multi = {h: sorted(ts) for h, ts in hands.items() if len(ts) >= 2}
    w(f"{len(info)} documents; {len(labels)} attributed tablets in {len(hands)} hands, {len(multi)} hands with "
      f"two or more tablets; {len(pairs)} document pairs share >= {MIN_SHARED} sign classes")
    w()
    r0 = t0(info, pairs, labels, rng)
    w(f"T0 positive control, faces of one tablet vs different hands at one site: AUC {r0['auc']:.3f} "
      f"[{r0['ci95'][0]:.3f}, {r0['ci95'][1]:.3f}] ({r0['n_same_tablet']} vs {r0['n_diff_scribe']} pairs) -> "
      f"{'passes' if r0['passes'] else 'FAILS'}")
    r1 = t1(info, pairs, labels, rng)
    w(f"T1 hands, same vs different hand, different tablets, same site: AUC {r1['auc']:.3f}, p = {r1['p']:.4f} "
      f"({r1['n_same']} vs {r1['n_diff']} pairs)")
    r2 = t2(info, pairs, labels, rng)
    w(f"T2 leave-one-tablet-out attribution: {r2['top1']} of {r2['tried']} tablets to the right hand, p = {r2['p']:.3f}")
    _, _, pairs_iou = load("sim_iou", MIN_SHARED)
    s1 = t1(info, pairs_iou, labels, rng)
    _, _, pairs5 = load("sim", 5)
    s5 = t1(info, pairs5, labels, rng)
    w(f"secondary: T1 on silhouette overlap AUC {s1['auc']:.3f}, p = {s1['p']:.4f}; "
      f"T1 at >= 5 shared classes AUC {s5['auc']:.3f}, p = {s5['p']:.4f} ({s5['n_same']} vs {s5['n_diff']})")
    verdict = ("CONTROL_FAILS" if not r0["passes"] else
               "HANDS_DETECTED" if r1["p"] < ALPHA else "HANDS_NOT_DETECTED")
    w()
    w(f"VERDICT: {verdict}")
    # post hoc, added after the results above were seen: the silhouette measure's own control and attribution
    ph0 = t0(info, pairs_iou, labels, rng)
    ph2 = t2(info, pairs_iou, labels, rng)
    w()
    w("POST HOC (designed after the results above): the silhouette measure under the same tests")
    w(f"   T0 on silhouette overlap: AUC {ph0['auc']:.3f} [{ph0['ci95'][0]:.3f}, {ph0['ci95'][1]:.3f}] "
      f"({ph0['n_same_tablet']} vs {ph0['n_diff_scribe']} pairs) -> {'passes' if ph0['passes'] else 'fails'}")
    w(f"   T2 on silhouette overlap: {ph2['top1']} of {ph2['tried']} tablets to the right hand, p = {ph2['p']:.3f}")
    leads = t3(info, pairs, labels) if verdict == "HANDS_DETECTED" else []
    if leads:
        w()
        w("T3 leads (post hoc): unattributed documents, nearest hand at their site, largest margins first")
        for r in leads[:15]:
            w(f"   {r['doc']:12} {r['nearest']:16} sim {r['sim']:+.3f}  next {r['next']:16} margin {r['margin']:+.3f}")
    result = {"round": "r720", "design_fixed_before_results": True, "seed": SEED, "perms": PERMS, "boot": BOOT,
              "min_shared": MIN_SHARED, "alpha": ALPHA, "n_docs": len(info), "n_tablets_attributed": len(labels),
              "hands_multi": multi, "t0": r0, "t1": r1, "t2": r2, "secondary": {"t1_iou": s1, "t1_min5": s5},
              "post_hoc": {"t0_iou": ph0, "t2_iou": ph2},
              "verdict": verdict, "t3_leads": leads, "similarity_inputs": d["inputs"], "similarity_params": d["params"]}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
