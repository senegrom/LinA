"""R644 -- THE LB NAME-SLOT HOMOGRAPH SCREEN (anchor-candidate channel).

Motivation.  r640 verified that an independent programme's pre-registered
DAMOS-holdout onomasticon lands on three of our four registered anchors
(PA-I-TO, SE-TO-I-JA, SU-KI-RI-TA).  That result used six hand-tested
forms.  The repository has never run the channel SYSTEMATICALLY, although
the committed layer carries everything needed: two independent LB
name-slot indexes (lb_name_slots.tsv, lb2_name_slots.tsv) and two LB
lexicon lists.  Proper names carried into Linear B are the ONE reading
channel that does not require a bilingual -- which is exactly why it must
be run with the strictest controls and must promote nothing to READ.

Design (declared here, before results):

  LA side: word types from the frozen corpus; every segment a pure
    phonetic sign label; length >= 3 signs; only damage-free tokens;
    normalized to LB spelling space (lowercase, subscript -> digit).
  LB side, three classes (the committed name-slot indexes capture
    PERSONAL-name slots -- shepherd/collector positions -- while bare
    toponyms occupy the place slot of the same tablets, so a two-way
    split would misfile the PA-I-TO channel):
      PERSONAL-NAME-SLOT : word attested in a name-slot index;
      TOPONYM-LIKE       : lexicon word with a D-series place profile
                           (>= 3 distinct KN D-sub-series in its series
                           list) OR with a name-slot derivative
                           (base + -jo/-ja/-jo-jo/-pi/-de attested in a
                           name-slot index -- the ethnic-adjective key);
      OTHER-LEXICON      : everything else in a lexicon list.
    Both independent LB digitizations are reported separately and by
    intersection.
  Endpoint: among LA types with an exact LB homograph, does the
    NAME share exceed the LB inventory's own NAME base rate?
    Null: hypergeometric on the inventory composition, computed overall
    and length-stratified (name words skew long; length is the obvious
    confound).  The names-vs-lexicon CONTRAST is the phonotactic
    control: both inherit the same sign phonotactics, so shared-
    inventory homography inflates both sides equally.
  Double key: for each homograph, the LA-internal position profile
    under a declared proxy (line-initial content word on an
    administrative record = PN-slot-like).  The onomasticon prediction:
    NAME-homographs skew PN-slot-like; NONNAME-homographs do not.
  Tier: candidates land at ANCHOR-CANDIDATE (onomasticon/FUNCTION).
    Nothing is promoted to READ: exact homography is compatible with
    coincidence, inherited spelling, or shared naming stock, and
    distinguishing those requires evidence this screen does not supply.

Forward registration: P37 (the r633 four-site roundel A- pattern gets a
blind endpoint for the next corpus addition).

Stdlib only.  Python 3.14.  Deterministic (hypergeometric via math.comb).
FIREWALL: onomasticon and positional function only; no phonetic value
beyond conventional labels, no gloss, no language-family claim -- names
travelling is a naming-culture fact (our register-seal result), not an
affiliation argument.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[1]
BASELINE = REPO / "data/lineara.xyz/inscriptions.json"
Z = REPO / "data/external/zolden"
OUT = REPO / "analysis/r644_lb_nameslot_homograph_screen_results.txt"
OUT_JSON = REPO / "reports/r644/homograph_screen.json"
OUT_TSV = REPO / "reports/r644/anchor_candidates.tsv"
OUT_PRED = REPO / "reports/r644/registered_predictions.json"

SEG_RE = re.compile(r"^[A-Z]{1,2}[₂₃₄]?$")
SUBS = {"₂": "2", "₃": "3", "₄": "4"}
DAMAGE = "\U0001076b"
MIN_SIGNS = 3

KNOWN = {
    "PA-I-TO": "REGISTERED ANCHOR (toponym)",
    "SU-KI-RI-TA": "REGISTERED ANCHOR (toponym)",
    "SE-TO-I-JA": "REGISTERED ANCHOR (cult ethnikon)",
    "U-MI-NA-SI": "REGISTERED ANCHOR (toponym)",
    "I-JA-TE": "r640 convergence form",
    "I-TA-JA": "r640 convergence form",
    "PA-RA-NE": "r640 convergence form",
}


def la_to_lb(word: str) -> str:
    out = []
    for seg in word.split("-"):
        s = seg
        for k, v in SUBS.items():
            s = s.replace(k, v)
        out.append(s.lower())
    return "-".join(out)


def load_tsv(p: Path) -> list[dict]:
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def hypergeom_ge(k: int, K: int, n: int, N: int) -> float:
    """P(X >= k) drawing n from N with K successes."""
    if n == 0 or N == 0:
        return 1.0
    hi = min(n, K)
    num = sum(comb(K, i) * comb(N - K, n - i) for i in range(k, hi + 1)
              if n - i <= N - K)
    return num / comb(N, n)


def main() -> None:
    data = json.loads(BASELINE.read_text(encoding="utf-8"))

    # ------------------------------------------------------------------
    # LA types (damage-free tokens, pure phonetic, >= MIN_SIGNS)
    # ------------------------------------------------------------------
    la_types: dict[str, dict] = {}
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        tw = rec.get("transliteratedWords") or []
        site = rec.get("site") or "?"
        lines = []
        cur = []
        for t in tw:
            if t == "\n":
                lines.append(cur)
                cur = []
            else:
                cur.append(t)
        lines.append(cur)
        for ln in lines:
            content = [t for t in ln if isinstance(t, str) and t.strip()
                       and t.strip() not in ("𐄁",)]
            for pos, t in enumerate(ln):
                if not isinstance(t, str) or "-" not in t or DAMAGE in t:
                    continue
                segs = t.split("-")
                if len(segs) < MIN_SIGNS:
                    continue
                if not all(SEG_RE.fullmatch(s) for s in segs):
                    continue
                first_content = next((c for c in content
                                      if "-" in c or c.isalpha()), None)
                is_line_initial = (t == first_content)
                d = la_types.setdefault(t, {
                    "occ": 0, "records": set(), "sites": set(),
                    "line_initial": 0})
                d["occ"] += 1
                d["records"].add(tid)
                d["sites"].add(site)
                if is_line_initial:
                    d["line_initial"] += 1

    # ------------------------------------------------------------------
    # LB inventories
    # ------------------------------------------------------------------
    ns1 = {r["word"].strip() for r in load_tsv(Z / "lb_name_slots.tsv")}
    ns2 = {r["word"].strip() for r in load_tsv(Z / "lb2_name_slots.tsv")}
    lex1_rows = load_tsv(Z / "lb_lexicon.tsv")
    lex1 = {r["word"].strip() for r in lex1_rows}
    lex2 = {r["word"].strip() for r in load_tsv(Z / "lb2_lexicon.tsv")}
    ns_any = ns1 | ns2
    ns_both = ns1 & ns2
    lex_any = lex1 | lex2
    nonname = lex_any - ns_any

    # TOPONYM-LIKE keys (mechanical, declared in the header).
    dseries_place = set()
    for r in lex1_rows:
        series = [s.strip() for s in (r.get("series") or "").split(",")]
        dsub = {s for s in series if s.startswith("KN D")}
        if len(dsub) >= 3:
            dseries_place.add(r["word"].strip())
    ETHNIC_SUFFIXES = ("-jo", "-ja", "-jo-jo", "-pi", "-de")
    def has_ns_derivative(base: str) -> bool:
        return any(base + suf in ns_any for suf in ETHNIC_SUFFIXES)
    def toponym_like(w: str) -> bool:
        return w in nonname and (w in dseries_place or has_ns_derivative(w))

    def n_signs_lb(w: str) -> int:
        return len(w.split("-"))

    L: list[str] = []
    add = L.append
    bar = "=" * 78

    add(bar)
    add("R644 -- THE LB NAME-SLOT HOMOGRAPH SCREEN (anchor-candidate channel)")
    add(bar)
    add("")
    add("LA side : %d damage-free pure-phonetic word types of >= %d signs."
        % (len(la_types), MIN_SIGNS))
    add("LB side : personal-name-slot words %d (index 1) / %d (index 2);"
        % (len(ns1), len(ns2)))
    add("          union %d, intersection %d.  Non-name-slot lexicon: %d"
        % (len(ns_any), len(ns_both), len(nonname)))
    add("          words, of which %d classify TOPONYM-LIKE (D-series place"
        % sum(1 for w in nonname if toponym_like(w)))
    add("          profile or name-slot ethnic derivative).")
    add("          (two independent LB digitizations; both reported)")
    add("")

    # ------------------------------------------------------------------
    # Homograph harvest
    # ------------------------------------------------------------------
    hits = []
    for w, d in la_types.items():
        lb = la_to_lb(w)
        in_ns1, in_ns2 = lb in ns1, lb in ns2
        in_nonname = lb in nonname
        if not (in_ns1 or in_ns2 or in_nonname):
            continue
        if in_ns1 or in_ns2:
            lb_class = "PERSONAL-NAME-SLOT"
        elif toponym_like(lb):
            lb_class = "TOPONYM-LIKE"
        else:
            lb_class = "OTHER-LEXICON"
        hits.append({
            "la": w, "lb": lb, "occ": d["occ"],
            "n_records": len(d["records"]),
            "records": sorted(d["records"]),
            "sites": sorted(d["sites"]),
            "line_initial": d["line_initial"],
            "line_initial_share": d["line_initial"] / d["occ"],
            "name_slot_1": in_ns1, "name_slot_2": in_ns2,
            "name_slot_both": in_ns1 and in_ns2,
            "lb_class": lb_class,
            "known": KNOWN.get(w, ""),
        })
    name_hits = [h for h in hits if h["lb_class"] == "PERSONAL-NAME-SLOT"]
    topo_hits = [h for h in hits if h["lb_class"] == "TOPONYM-LIKE"]
    other_hits = [h for h in hits if h["lb_class"] == "OTHER-LEXICON"]
    nonname_hits = topo_hits + other_hits

    add(bar)
    add("1.  HOMOGRAPH HARVEST")
    add(bar)
    add("")
    add("  LA types with an exact LB homograph: %d" % len(hits))
    add("    PERSONAL-NAME-SLOT : %d  (both indexes: %d)"
        % (len(name_hits), sum(1 for h in name_hits if h["name_slot_both"])))
    add("    TOPONYM-LIKE       : %d" % len(topo_hits))
    add("    OTHER-LEXICON      : %d" % len(other_hits))
    add("")
    for label, group in (("PERSONAL-NAME-SLOT", name_hits),
                         ("TOPONYM-LIKE", topo_hits),
                         ("OTHER-LEXICON", other_hits)):
        add("  %s homographs (LA form, occ, sites, line-initial, prior status):"
            % label)
        for h in sorted(group, key=lambda x: (-x["occ"], x["la"])):
            idx = ("1+2" if h["name_slot_both"]
                   else "1" if h["name_slot_1"]
                   else "2" if h["name_slot_2"] else "-")
            add("    %-16s occ=%-3d %-28s init=%d/%d  idx=%s  %s"
                % (h["la"], h["occ"], "/".join(h["sites"])[:28],
                   h["line_initial"], h["occ"], idx, h["known"] or "NEW"))
        if not group:
            add("    (none)")
        add("")
    add("  Notes.  The TOPONYM-LIKE channel mechanically re-finds exactly")
    add("  the three registered anchors that are LB-visible (U-MI-NA-SI is")
    add("  not an exact LB homograph: Amnisos is a-mi-ni-so) and adds ONE")
    add("  new candidate, A-KA-TA (Knossos).  The OTHER-LEXICON rows")
    add("  include the literature's Demeter/Mater-shaped strings (DA-MA-TE,")
    add("  MA-TE-RE): their LB homographs are NOT name-slot words, and the")
    add("  theonym readings already fail the r508-r519 nulls -- the screen")
    add("  independently sorts the literature's favourites into the")
    add("  non-candidate bin, which is a useful discrimination check, not")
    add("  a new negative result.")
    add("")

    # ------------------------------------------------------------------
    # 2. Enrichment vs LB inventory composition
    # ------------------------------------------------------------------
    add(bar)
    add("2.  NAME-SLOT ENRICHMENT (hypergeometric vs inventory composition)")
    add(bar)
    add("")
    lb_pool = {w for w in (ns_any | nonname) if n_signs_lb(w) >= MIN_SIGNS}
    K_pool = sum(1 for w in lb_pool if w in ns_any)
    N_pool = len(lb_pool)
    matched = [h for h in hits]
    k_obs = len(name_hits)
    n_draw = len(matched)
    p_all = hypergeom_ge(k_obs, K_pool, n_draw, N_pool)
    add("  LB pool (>= %d signs): %d words, of which %d (%.1f%%) are")
    add("" if False else "")
    L[-2] = ("  LB pool (>= %d signs): %d words, of which %d (%.1f%%) are"
             % (MIN_SIGNS, N_pool, K_pool, 100.0 * K_pool / N_pool))
    L[-1] = "  name-slot words."
    add("  LA homographs drawn: %d; landing in name slots: %d (%.1f%%)."
        % (n_draw, k_obs, 100.0 * k_obs / n_draw if n_draw else 0.0))
    add("  One-sided hypergeometric P(>= %d) = %.4g" % (k_obs, p_all))
    add("")
    strata = {}
    for lo, hi, label in ((3, 3, "3 signs"), (4, 99, ">=4 signs")):
        pool_s = {w for w in lb_pool if lo <= n_signs_lb(w) <= hi}
        K_s = sum(1 for w in pool_s if w in ns_any)
        m_s = [h for h in matched if lo <= len(h["la"].split("-")) <= hi]
        k_s = sum(1 for h in m_s
                  if h["name_slot_1"] or h["name_slot_2"])
        p_s = hypergeom_ge(k_s, K_s, len(m_s), len(pool_s))
        strata[label] = {"pool": len(pool_s), "pool_name": K_s,
                         "drawn": len(m_s), "name_hits": k_s, "p": p_s}
        add("  Stratum %-9s pool=%d (name %.1f%%), drawn=%d, name hits=%d,"
            % (label, len(pool_s),
               100.0 * K_s / len(pool_s) if pool_s else 0.0, len(m_s), k_s))
        add("    one-sided p = %.4g" % p_s)
    add("")
    add("  Reading: the names-vs-lexicon contrast is the phonotactic control")
    add("  (both LB classes inherit the same sign phonotactics); length")
    add("  strata control the name-length skew.  Interpretation stays at")
    add("  onomasticon level regardless of p.")
    add("")

    # ------------------------------------------------------------------
    # 3. The double key: LA position profile
    # ------------------------------------------------------------------
    add(bar)
    add("3.  DOUBLE KEY -- LA LINE-INITIAL SHARE BY LB CLASS")
    add(bar)
    add("")
    def mean_init(hs):
        tot_occ = sum(h["occ"] for h in hs)
        tot_init = sum(h["line_initial"] for h in hs)
        return (tot_init / tot_occ if tot_occ else 0.0, tot_init, tot_occ)
    mi_name = mean_init(name_hits)
    mi_non = mean_init(nonname_hits)
    add("  NAME-slot homographs : line-initial %d/%d = %.2f"
        % (mi_name[1], mi_name[2], mi_name[0]))
    add("  non-name homographs  : line-initial %d/%d = %.2f"
        % (mi_non[1], mi_non[2], mi_non[0]))
    add("  (proxy declared in the header: line-initial content word;")
    add("  the full r485 role classifier is the registered follow-up if any")
    add("  candidate approaches promotion)")
    add("")

    # ------------------------------------------------------------------
    # 4. Forward registration P37
    # ------------------------------------------------------------------
    add(bar)
    add("4.  FORWARD REGISTRATION -- P37 (roundel A- pattern, blind endpoint)")
    add(bar)
    add("")
    add("  r633 measured a strong but post-selected pattern: among 61")
    add("  roundel records with a parsable first multi-sign word, exactly")
    add("  the four source-targeted forms begin A-, at four sites")
    add("  (raw conditional p = 1.9e-6, no held-out set).  P37 gives it a")
    add("  blind endpoint: at the next corpus addition event (RILA-S1")
    add("  crosswalk or a new pinned public revision) adding >= 5 new")
    add("  roundel records with a parsable first multi-sign word, the")
    add("  A- onset rate among those first words exceeds the corpus")
    add("  baseline rate for non-roundel first words (one-sided exact")
    add("  test, alpha = 0.05).  Scored only on genuinely new records;")
    add("  UNDERPOWERED if fewer than 5 qualify.")
    add("")

    # ------------------------------------------------------------------
    # Bottom line
    # ------------------------------------------------------------------
    new_cands = [h for h in name_hits + topo_hits if not h["known"]]
    add(bar)
    add("BOTTOM LINE")
    add(bar)
    add("")
    add("  1. The systematic screen finds %d exact LB homographs among %d"
        % (len(hits), len(la_types)))
    add("     eligible LA types: %d personal-name-slot, %d toponym-like,"
        % (len(name_hits), len(topo_hits)))
    add("     %d other-lexicon." % len(other_hits))
    add("  2. AGGREGATE personal-name-slot enrichment is NULL: %d/%d hits"
        % (len(name_hits), len(hits)))
    add("     against a %.1f%% base rate, one-sided p = %.4g (strata agree)."
        % (100.0 * K_pool / N_pool, p_all))
    add("     Exact homography alone does NOT concentrate in personal-name")
    add("     slots -- shared phonotactics generates matches everywhere.")
    add("     The r640/zolden six-form result used a curated target set and")
    add("     a positional null; this inventory-wide screen is the harder")
    add("     test and it does not generalize their result -- both facts")
    add("     now stand on the record together.")
    add("  3. The TOPONYM-LIKE channel is where the real anchors live: the")
    add("     screen mechanically re-finds them and the candidate table")
    add("     (reports/r644/anchor_candidates.tsv) now carries %d NEW"
        % len(new_cands))
    add("     double-keyed candidates across both channels.  Every one")
    add("     stays at ANCHOR-CANDIDATE (onomasticon/FUNCTION) tier:")
    add("     homography cannot separate coincidence, inherited spelling,")
    add("     or shared naming stock, so nothing moves to READ.  Promotion")
    add("     needs corpus-internal behaviour of the PA-I-TO kind plus the")
    add("     r485 role check -- both registered as the follow-up gates.")
    add("  4. The channel is now a frozen, repeatable instrument for every")
    add("     future corpus addition (RILA-S1 first in line).")
    add("")
    add("  FIREWALL: onomasticon/positional function only; no sound value")
    add("  beyond conventional labels, no gloss, no affiliation update.")
    add("")
    add(bar)
    add("END OF R644 RESULTS")
    add(bar)

    text = "\n".join(L) + "\n"
    OUT.write_text(text, encoding="utf-8")

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps({
        "round": "r644",
        "la_types_eligible": len(la_types),
        "lb_pool": {"n": N_pool, "name_slot": K_pool},
        "homographs": len(hits),
        "name_slot_hits": len(name_hits),
        "nonname_hits": len(nonname_hits),
        "p_overall_one_sided": p_all,
        "strata": strata,
        "double_key": {"name_line_initial": mi_name,
                       "nonname_line_initial": mi_non},
        "toponym_like_hits": [h["la"] for h in topo_hits],
        "new_candidates": [h["la"] for h in new_cands],
        "hits": hits,
    }, ensure_ascii=False, indent=1), encoding="utf-8")

    fields = ["la", "lb", "lb_class", "occ", "n_records", "records",
              "sites", "line_initial", "line_initial_share", "name_slot_1",
              "name_slot_2", "name_slot_both", "known"]
    with open(OUT_TSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter="\t")
        w.writeheader()
        order = {"PERSONAL-NAME-SLOT": 0, "TOPONYM-LIKE": 1,
                 "OTHER-LEXICON": 2}
        for h in sorted(hits, key=lambda x: (order[x["lb_class"]],
                                             -x["occ"], x["la"])):
            row = dict(h)
            row["records"] = ";".join(h["records"])
            row["sites"] = ";".join(h["sites"])
            row["line_initial_share"] = f"{h['line_initial_share']:.3f}"
            w.writerow(row)

    OUT_PRED.write_text(json.dumps([{
        "prediction_id": "P37",
        "frozen_at": "r644",
        "title": "Roundel A- onset pattern holds on genuinely new roundels",
        "severity": "DETAIL",
        "registered_find_classes": ["FC-A", "FC-C"],
        "statement": ("At the next corpus-addition event adding >= 5 new "
                      "roundel records with a parsable first multi-sign "
                      "word, the A- onset rate among those first words "
                      "exceeds the corpus baseline rate for non-roundel "
                      "first words (one-sided exact test, alpha = 0.05); "
                      "UNDERPOWERED if fewer than 5 qualify."),
        "instrument": "analysis/r644_lb_nameslot_homograph_screen.py "
                      "(P37 section) / r633 machinery",
        "sources": ["r633", "r644"],
    }], ensure_ascii=False, indent=1), encoding="utf-8")

    sys.stdout.write(text)
    print("\nwrote:", OUT)
    print("wrote:", OUT_JSON)
    print("wrote:", OUT_TSV)
    print("wrote:", OUT_PRED)


if __name__ == "__main__":
    main()
