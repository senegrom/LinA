"""R503 robustness probe: (a) confirm the SI-KA SEAL_WHO p is stable across
MIN_POOL choices and band widths; (b) show the SEAL_WHO null pool members so the
borderline p=0.048 is transparent; (c) sanity-check the empirical p formula."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
sys.path.insert(0, str(ROOT / "analysis"))
import json
import r476_document_genre_typology as R476
import r478_admin_entry_template as R478
import r503_opaque_word_meaning_tests as R503  # reuse its machinery


def main():
    data = json.loads((ROOT / "data" / "lineara.xyz" / "inscriptions.json").read_text(encoding="utf-8"))
    vals = {k: v for k, v in data.items() if isinstance(v, dict)}
    genre = {}
    for rid, rec in vals.items():
        f = R476.features(rid, rec)
        g, mix, _ = R476.classify(f)
        genre[rid] = (g, "+".join(mix) if mix else "")
    feats = R503.build_type_features(vals, genre)

    nt = R503.norm("SI-KA")
    obs = R503.class_score("SEAL_WHO", feats[nt])
    print(f"SI-KA SEAL_WHO score = {obs}")
    anchor_nts = {R503.norm(a) for lst in R503.ANCHORS.values() for a in lst}

    # Show all SEAL_WHO scores by band width
    nd = feats[nt].ndoc
    print(f"\nSI-KA ndoc={nd}; SEAL_WHO scores of pool by band:")
    for band in (1, 2, 3, 4):
        pool = []
        members = []
        for n2, tf in feats.items():
            if n2 == nt or n2 in anchor_nts:
                continue
            if abs(tf.ndoc - nd) <= band:
                sc = R503.class_score("SEAL_WHO", tf)
                pool.append(sc)
                if sc > 0:
                    members.append((n2, tf.ndoc, round(sc, 2)))
        n = len(pool)
        ge = sum(1 for x in pool if x >= obs)
        p = (ge + 1) / (n + 1)
        print(f"  band +/-{band}: pool={n:>4}  ge={ge}  p={p:.3f}  "
              f"sole-nodule-positive members: {members}")

    # robustness to MIN_POOL
    print("\nSI-KA p across MIN_POOL settings (adaptive band):")
    for mp in (20, 30, 40, 50, 80):
        R503.MIN_POOL = mp
        r = R503.freq_matched_null(nt, "SEAL_WHO", feats)
        print(f"  MIN_POOL={mp:>3}: band={r['band']} pool={r['n_pool']:>4} "
              f"p={r['p']:.3f} z={r['z']:+.2f} pct={r['pct']:.0f}")

    # empirical-p sanity: a word that IS in the pool and is the max should get
    # p = (#ties+1)/(n+1); verify with I-RA2 (another sole-nodule word, score 1)
    R503.MIN_POOL = 30
    nt2 = R503.norm("I-RA2")
    if nt2 in feats:
        r2 = R503.freq_matched_null(nt2, "SEAL_WHO", feats)
        print(f"\nI-RA2 (anchor, sole-nodule) SEAL_WHO: score={R503.class_score('SEAL_WHO', feats[nt2]):.2f} "
              f"p={r2['p']:.3f} pool={r2['n_pool']} -- should also be highly significant")


if __name__ == "__main__":
    main()
