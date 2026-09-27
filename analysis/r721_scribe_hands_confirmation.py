"""
R721 -- CONFIRMING R720'S SILHOUETTE LEAD ON DOCUMENTS R720 NEVER SAW (registered before the held-out data existed)
================================================================================================================

Why. R720's registered verdict was CONTROL_FAILS: its primary features (VGG19) did not separate scribal hands, and
the same-object control was underpowered. Its secondary measure, silhouette overlap, did separate them
(AUC 0.630, p = 0.007). That is a lead, not a result, because the measure was one of two secondaries.

Test. The same question, asked of new data with the silhouette measure fixed in advance as primary.
  - Documents: SigLA documents with 8-14 identified signs, which R720 excluded (it used 15 and up). Their
    similarities come from tools/signreader/scribe_hands.py --r721 (reports/r721/scribe_doc_similarity_min8.json).
  - Pairs: every usable pair (at least MIN_SHARED = 3 shared sign classes, as in R720) with at least one held-out
    document, at one site, on different tablets, both attributed.
  - Statistic: AUC of silhouette overlap, same hand against different hands. The null shuffles the scribe labels
    among the attributed tablets within each site (10,000 shuffles), as in R720.
  - Verdict: CONFIRMED if p < 0.05, NOT_CONFIRMED otherwise.
  - Reported, not in the verdict: the VGG19 measure on the same pairs, and the same-object control on held-out
    face pairs.
Claim ceiling as in R720: agreement with the epigraphers' hands validates the method against them, not the reverse.
Standard library only; seeded, deterministic.
"""
from __future__ import annotations

import importlib.util
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SIM_JSON = ROOT / "reports" / "r721" / "scribe_doc_similarity_min8.json"
OUT_JSON = ROOT / "reports" / "r721" / "scribe_hands_confirmation.json"
OUT_RESULTS = ROOT / "analysis" / "r721_scribe_hands_confirmation_results.txt"
SEED, PERMS, MIN_SHARED, R720_MIN_SIGNS, ALPHA = 721, 10_000, 3, 15, 0.05

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


def _r720():
    spec = importlib.util.spec_from_file_location("r720_for_r721", ROOT / "analysis" / "r720_scribe_hands.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["r720_for_r721"] = mod
    spec.loader.exec_module(mod)
    return mod


def held_out_pairs(d: dict, key: str) -> list[tuple]:
    docs, info, sim, shared = d["docs"], d["info"], d[key], d["shared"]
    new = {x for x in docs if info[x]["n_signs"] < R720_MIN_SIGNS}
    out = []
    for a in range(len(docs)):
        for b in range(a + 1, len(docs)):
            if sim[a][b] is None or shared[a][b] < MIN_SHARED:
                continue
            if docs[a] in new or docs[b] in new:
                out.append((docs[a], docs[b], sim[a][b]))
    return out


def test(r720, info, pairs, labels, rng) -> dict:
    pos, neg = r720.t1_sets(info, pairs, labels)
    obs = r720.auc(pos, neg) if pos and neg else None
    if obs is None:
        return {"auc": None, "p": None, "n_same": len(pos), "n_diff": len(neg)}
    ge = sum(1 for _ in range(PERMS) if (lambda pn: pn[0] and pn[1] and r720.auc(*pn) >= obs)(
        r720.t1_sets(info, pairs, r720.shuffled(labels, info, rng))))
    return {"auc": obs, "p": (1 + ge) / (1 + PERMS), "n_same": len(pos), "n_diff": len(neg)}


def main() -> dict:
    r720 = _r720()
    rng = random.Random(SEED)
    d = json.loads(SIM_JSON.read_text(encoding="utf-8"))
    info = d["info"]
    labels = r720.tablet_labels(info)
    new_docs = sorted(x for x in d["docs"] if info[x]["n_signs"] < R720_MIN_SIGNS)
    new_attr = [x for x in new_docs if info[x]["scribe"]]
    w("=" * 78)
    w("R721 -- CONFIRMING R720'S SILHOUETTE LEAD ON DOCUMENTS R720 NEVER SAW")
    w("=" * 78)
    w(f"{len(d['docs'])} documents with >= 8 identified signs; {len(new_docs)} held out from R720 (8-14 signs), "
      f"{len(new_attr)} of them attributed")
    pairs = held_out_pairs(d, "sim_iou")
    main_r = test(r720, info, pairs, labels, rng)
    w(f"PRIMARY  silhouette overlap, held-out pairs: AUC {main_r['auc']:.3f}, p = {main_r['p']:.4f} "
      f"({main_r['n_same']} same-hand vs {main_r['n_diff']} different-hand pairs)")
    vgg = test(r720, info, held_out_pairs(d, "sim"), labels, rng)
    w(f"reported VGG19 measure, same pairs: AUC {vgg['auc']:.3f}, p = {vgg['p']:.4f}")
    face = [(a, b, s) for a, b, s in pairs if info[a]["tablet"] == info[b]["tablet"]]
    w(f"reported held-out face pairs (same tablet): {len(face)}"
      + (f", mean silhouette overlap {sum(s for *_, s in face) / len(face):.3f}" if face else ""))
    verdict = "CONFIRMED" if main_r["p"] is not None and main_r["p"] < ALPHA else "NOT_CONFIRMED"
    w()
    w(f"VERDICT: {verdict}")
    result = {"round": "r721", "registered_before_data": True, "seed": SEED, "perms": PERMS,
              "min_shared": MIN_SHARED, "held_out_rule": f"n_signs < {R720_MIN_SIGNS}", "n_docs": len(d["docs"]),
              "held_out_docs": new_docs, "held_out_attributed": new_attr, "primary": main_r, "vgg_same_pairs": vgg,
              "held_out_face_pairs": len(face), "verdict": verdict, "similarity_inputs": d["inputs"],
              "similarity_params": d["params"]}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
