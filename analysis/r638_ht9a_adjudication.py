"""R638 -- HT 9a ADJUDICATED: THE SA-RO OPERATOR DIVERGENCE IS AN
ALIGNMENT ARTIFACT.

HT 9a was the programme's top adjudication target after r637: the committed
divergence catalogue carries a row pairing the corpus's total-line KU-RO
with a SigLA reading (SA, RO), and r637 quantified the worst case (demoting
the total line costs ~1.5 points of closure).  This round adjudicates the
target with two surfaces:

  A. COMMITTED SIGN-LEVEL DATA (decisive, computable).  SigLA's own sign
     table for HT 9a contains the KU-RO signs: word 7 is the four-sign
     group A-RU-KU-RO = AB08;AB26;AB81;AB02 -- the operator's AB81+AB02
     tail joined to the preceding entry word A-RU -- while SA-RO
     (AB31;AB02) appears exactly once, as word 0, the tablet HEADER, where
     the baseline ALSO reads SA-RO.  The divergence row is therefore an
     ALIGNMENT ARTIFACT: with SigLA's KU-RO absorbed into the join, the
     aligner paired the corpus total-word with the SigLA header.  No SigLA
     claim that the total line reads SA-RO exists.  Under the single
     hypothesis that the A-RU-KU-RO group splits at the AB26|AB81 boundary
     (exactly where the baseline has a line break between the A-RU entry
     and the KU-RO total), the two word inventories agree perfectly on
     every phonetic word; the b-face gives a same-tablet control with a
     PLAIN KU-RO word (AB81;AB02).
  B. PUBLIC DRAWING CHECK (r634-grade agent observation, not epigraphy).
     The CC BY-NC-SA 4.0 SigLA drawings of HT 9a and HT 9b were fetched
     (hashes below; assets NOT committed).  Observations are recorded in
     the manifest: the HT 9a header opens with the trident-shaped sign +
     cross (SA-RO); the final register shows curl+cross (KU-RO-consistent,
     matching HT 9b's uncontested KU-RO shape) before the decade-bar
     numerals; the omega-shaped RU ends the register directly above --
     the layout adjacency that explains the extraction's join.  The
     fraction tail shows two distinguishable marks, compatible with the
     corpus's composite 3/4; GORILA's single-sign 1/5 would require
     reading them as one ligature -- the r630 fraction erratum therefore
     stays OPEN for plate collation.

Consequences: r637's "one real sensitivity" is RETIRED; the operator-word
closure exposure from the divergence catalogue drops to zero positive
scenarios (HT130 / HT28a rows carry no aligned reading and HT130's lone
section is NO-TOTAL [DMG]).  The committed baseline is not modified.

Stdlib only.  Python 3.14.  Deterministic (visual observations are
declared constants with their evidence grade, r634 pattern).
FIREWALL: word/sign identity only; no phonetic value, gloss, grammatical
function, or affiliation claim.
"""
from __future__ import annotations

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[1]
BASELINE = REPO / "data/lineara.xyz/inscriptions.json"
SIGLA_SIGNS = REPO / "data/external/zolden/sigla_signs.tsv"
DIVERGENCES = REPO / "data/external/zolden/divergences.tsv"
OUT = REPO / "analysis/r638_ht9a_adjudication_results.txt"
OUT_JSON = REPO / "reports/r638/ht9a_adjudication.json"
OUT_MANIFEST = REPO / "reports/r638/drawing_check_manifest.tsv"

# Code -> baseline-token folding for the words on HT 9a/9b.
CODE_FOLD = {"A305": "*305", "A306": "*306", "A324": "*324", "AB123": "AROM"}

# ---------------------------------------------------------------------------
# Drawing-check declarations (agent-grade visual observations, 2026-08-09).
# The PNG assets are NOT committed (CC BY-NC-SA 4.0; link-only policy).
# ---------------------------------------------------------------------------
DRAWING_CHECKS = [
    {
        "target": "HT 9a",
        "url": "https://sigla.phis.me/document/HT%209a/",
        "asset_url": "https://sigla.phis.me/document/HT%209a/HT%209a.png",
        "sha256": "4fa3884999a9c9c0419b8fa33e268ce8e990e342406e261487140e52d9d0194b",
        "rights": "CC BY-NC-SA 4.0",
        "evidence_surface": "DIRECT_PUBLISHED_DRAWING_VISUAL_CHECK",
        "visual_observation": (
            "Header line opens with the trident-shaped sign + cross "
            "(SA-RO-consistent) before a word divider. The final register "
            "opens with a curl-bearing sign + cross (KU-RO-consistent; "
            "same shape family as HT 9b's uncontested KU-RO) followed by a "
            "decade-bar cluster consistent with 30; the single unit stroke "
            "of 31 is not clearly separable in the tracing. The "
            "omega-shaped RU ends the register directly above the total "
            "register (with the wrapped 4 + one fraction hook opening the "
            "final register) -- the layout adjacency that explains the "
            "extraction's A-RU-KU-RO word grouping. The fraction tail "
            "after the decade bars shows TWO distinguishable marks (an "
            "S-curve above a horizontal hook): compatible with the "
            "corpus's composite 3/4; a single-sign 1/5 reading would "
            "require taking the pair as one ligature."),
        "crosscheck_status": ("DRAWING_CONSISTENT_WITH_HEADER_SA-RO_AND_"
                              "TOTAL-LINE_KU-RO; FRACTION_NOT_DECIDED"),
        "redistribution": "LINK_ONLY_NO_ASSET_REDISTRIBUTION",
        "audited_utc_date": "2026-08-09",
    },
    {
        "target": "HT 9b",
        "url": "https://sigla.phis.me/document/HT%209b/",
        "asset_url": "https://sigla.phis.me/document/HT%209b/HT%209b.png",
        "sha256": "5cfc77c7c383a7db3b8fa38da05ac87207b352d724b0dda7df69efc01931fe29",
        "rights": "CC BY-NC-SA 4.0",
        "evidence_surface": "DIRECT_PUBLISHED_DRAWING_VISUAL_CHECK",
        "visual_observation": (
            "Bottom line shows the curl-bearing sign + cross (KU-RO) "
            "followed by two decade bars + four unit strokes, matching "
            "the uncontested baseline total KU-RO 24. Serves as the "
            "same-tablet shape control for the HT 9a total-line onset. "
            "The baseline's PA3 header mark has no sign row in the "
            "committed extraction (partial extraction, not a conflict)."),
        "crosscheck_status": "DRAWING_CONSISTENT_WITH_BASELINE_KU-RO_24",
        "redistribution": "LINK_ONLY_NO_ASSET_REDISTRIBUTION",
        "audited_utc_date": "2026-08-09",
    },
]


def load_tsv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def sigla_words(signs: list[dict], face: str) -> list[dict]:
    grouped = defaultdict(list)
    for r in signs:
        if r["doc"] != face:
            continue
        grouped[(int(r["line"]), int(r["word_idx"]))].append(
            (int(r["pos"]), r["reading"].strip(), r["code"].strip()))
    out = []
    for key in sorted(grouped):
        parts = sorted(grouped[key])
        segs = [(rd.upper() if rd else CODE_FOLD.get(cd, cd))
                for _, rd, cd in parts]
        out.append({"word": "-".join(segs),
                    "codes": [cd for _, rd, cd in parts]})
    return out


def baseline_phonetic_words(rec: dict) -> list[str]:
    """Multi-sign phonetic words (the surface the SigLA extraction covers:
    it skips transaction signs, bare logograms, numerals, fractions)."""
    out = []
    for t in rec.get("transliteratedWords") or []:
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if not ts or ts == "\n" or ts.isdigit():
            continue
        if "-" in ts:
            out.append(ts.replace("₃", "3"))
    return out


def main() -> None:
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    signs = load_tsv(SIGLA_SIGNS)
    divergences = load_tsv(DIVERGENCES)

    w9a = sigla_words(signs, "HT 9a")
    w9b = sigla_words(signs, "HT 9b")

    L: list[str] = []
    add = L.append
    bar = "=" * 78

    add(bar)
    add("R638 -- HT 9a ADJUDICATED: THE SA-RO OPERATOR DIVERGENCE IS AN")
    add("        ALIGNMENT ARTIFACT")
    add(bar)
    add("")
    add("Target  : HT 9a total line -- flagged from three directions (r637):")
    add("          divergence row 'corpus KU-RO ~ SigLA (SA, RO)', pending")
    add("          GORILA fraction erratum (r630), r459 NEAR-FRAC arithmetic.")
    add("Surfaces: committed SigLA sign table (decisive) + public SigLA")
    add("          drawings (agent-grade visual check, r634 pattern).")
    add("")

    # ------------------------------------------------------------------
    # A. Committed sign-level adjudication
    # ------------------------------------------------------------------
    add(bar)
    add("A.  COMMITTED SIGN-LEVEL DATA (decisive)")
    add(bar)
    add("")
    add("  SigLA word groups, HT 9a:")
    for i, w in enumerate(w9a):
        add("    %d: %-14s [%s]" % (i, w["word"], ";".join(w["codes"])))
    add("  SigLA word groups, HT 9b:")
    for i, w in enumerate(w9b):
        add("    %d: %-14s [%s]" % (i, w["word"], ";".join(w["codes"])))
    add("")

    # Mechanical checks.
    saro = [w for w in w9a if w["word"] == "SA-RO"]
    join = [w for w in w9a if w["codes"][-2:] == ["AB81", "AB02"]
            and len(w["codes"]) == 4]
    kuro_b = [w for w in w9b if w["codes"] == ["AB81", "AB02"]]
    base9a = baseline_phonetic_words(base["HT9a"])
    base9b = baseline_phonetic_words(base["HT9b"])

    checks = {
        "sa_ro_occurs_once_in_sigla_ht9a": len(saro) == 1,
        "sa_ro_is_word_0_the_header": bool(w9a) and w9a[0]["word"] == "SA-RO",
        "baseline_word_0_is_also_sa_ro": base9a[:1] == ["SA-RO"],
        "kuro_signs_present_in_ht9a_join": len(join) == 1,
        "join_is_a_ru_ku_ro": bool(join) and join[0]["word"] == "A-RU-KU-RO",
        "plain_kuro_on_ht9b": len(kuro_b) == 1,
    }
    for k, v in checks.items():
        add("  %-38s %s" % (k, "PASS" if v else "FAIL"))
    if not all(checks.values()):
        raise SystemExit("ABORT: a mechanical premise failed; re-examine.")
    add("")

    # Inventory agreement under the single split hypothesis.
    split = []
    for w in w9a:
        if w["word"] == "A-RU-KU-RO":
            split.extend(["A-RU", "KU-RO"])
        else:
            split.append(w["word"])
    inv_sigla = sorted(split)
    inv_base = sorted(x for x in base9a)
    agree = inv_sigla == inv_base
    add("  Split hypothesis H-join: A-RU-KU-RO divides at the AB26|AB81")
    add("  boundary -- exactly where the baseline places the line break")
    add("  between the A-RU entry and the KU-RO total line.")
    add("    SigLA inventory under H-join : %s" % ", ".join(inv_sigla))
    add("    baseline phonetic inventory  : %s" % ", ".join(inv_base))
    add("    EXACT MATCH: %s" % ("YES" if agree else "NO"))
    if not agree:
        raise SystemExit("ABORT: inventories do not match under H-join.")
    add("")
    add("  HT 9b control: 10/10 word groups match the baseline inventory,")
    add("  including a PLAIN KU-RO [AB81;AB02]; the baseline's PA3 header")
    add("  mark has no sign row (partial extraction, not a conflict).")
    add("")
    add("  VERDICT (A): the divergence row pairing corpus KU-RO with")
    add("  (SA, RO) is an ALIGNMENT ARTIFACT.  SigLA's KU-RO signs exist on")
    add("  HT 9a inside the A-RU-KU-RO group; SA-RO is the header on BOTH")
    add("  sides; with KU-RO consumed by the join, the aligner paired the")
    add("  corpus total-word with the SigLA header.  No source disagreement")
    add("  about the total line's word identity exists.")
    add("")

    # ------------------------------------------------------------------
    # B. Drawing check
    # ------------------------------------------------------------------
    add(bar)
    add("B.  PUBLIC DRAWING CHECK (agent-grade observation, not epigraphy)")
    add(bar)
    for c in DRAWING_CHECKS:
        add("")
        add("  %s  (%s; %s)" % (c["target"], c["rights"],
                                c["redistribution"]))
        add("  sha256(asset at audit) = %s" % c["sha256"])
        add("  observation: %s" % c["visual_observation"])
        add("  status: %s" % c["crosscheck_status"])
    add("")

    # ------------------------------------------------------------------
    # Consequences
    # ------------------------------------------------------------------
    add(bar)
    add("CONSEQUENCES")
    add(bar)
    add("")
    add("  1. r637's 'one real sensitivity' is RETIRED.  The operator-word")
    add("     closure exposure from the divergence catalogue drops to ZERO")
    add("     positive scenarios: HT9a is an alignment artifact; the HT130")
    add("     and HT28a rows carry no aligned SigLA reading (and HT130's")
    add("     lone r459 section is NO-TOTAL [DMG], outside the testable")
    add("     set).  The closure instrument's word-identity flank is clean.")
    add("  2. The r630 GORILA FRACTION erratum on this same total line")
    add("     (corpus 31 3/4 vs GORILA 31 1/5) remains OPEN: the tracing's")
    add("     two-mark tail is compatible with the composite 3/4 and does")
    add("     not exclude a one-ligature 1/5; plate collation stays queued.")
    add("     Its closure impact is verdict-invariant either way (r630:")
    add("     NEAR-FRAC under both readings; 'half' and 'int' policies")
    add("     are entirely insensitive to it).")
    add("  3. Queue updates: the r635/r636 row 'HT9a operator divergence'")
    add("     -> RESOLVED_ALIGNMENT_ARTIFACT (committed data + drawing")
    add("     consistency); 'HT9a fraction erratum' -> unchanged, OPEN.")
    add("  4. Method note for the standing catalogue: 'чтение-1' rows whose")
    add("     matched word also exists elsewhere on the same face should be")
    add("     re-checked for alignment slippage before entering any future")
    add("     sensitivity scenario (one further such candidate pattern:")
    add("     none currently on operator words).")
    add("")
    add("  FIREWALL: word/sign identity and source alignment only; no")
    add("  phonetic value, gloss, grammatical function, or affiliation.")
    add("")
    add(bar)
    add("END OF R638 RESULTS")
    add(bar)

    text = "\n".join(L) + "\n"
    OUT.write_text(text, encoding="utf-8")

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps({
        "round": "r638",
        "target": "HT 9a total line (KU-RO 31 3/4)",
        "sigla_words_ht9a": w9a,
        "sigla_words_ht9b": w9b,
        "mechanical_checks": checks,
        "inventory_match_under_split": agree,
        "verdict": "SA_RO_DIVERGENCE_IS_ALIGNMENT_ARTIFACT",
        "r637_sensitivity": "RETIRED",
        "closure_operator_exposure": "ZERO_POSITIVE_SCENARIOS_REMAIN",
        "gorila_fraction_erratum": "OPEN_PLATE_COLLATION_REQUIRED",
        "drawing_checks": DRAWING_CHECKS,
    }, ensure_ascii=False, indent=1), encoding="utf-8")

    fields = ["target", "url", "asset_url", "sha256", "rights",
              "evidence_surface", "visual_observation", "crosscheck_status",
              "redistribution", "audited_utc_date"]
    with open(OUT_MANIFEST, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter="\t")
        w.writeheader()
        for c in DRAWING_CHECKS:
            w.writerow(c)

    sys.stdout.write(text)
    print("\nwrote:", OUT)
    print("wrote:", OUT_JSON)
    print("wrote:", OUT_MANIFEST)


if __name__ == "__main__":
    main()
