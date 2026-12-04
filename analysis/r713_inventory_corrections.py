"""
R713 -- CORRECTIONS FOUND BY THE ROUND INVENTORY
================================================

Why. The round inventory (R714) read every one of the 209 pre-R687 rounds that the current documents cite, each
against the sentences that cite it and against its own results. That reading turned up statements in the synopsis and
in PAPER_admin_system.md that their own sources do not support. Three analyses are invalidated by a design flaw or by
the Zakros support mistag (R529, R654, R702). This round records each correction with its evidence and re-runs the
three analyses.

POST HOC throughout: every item was found by reading, not pre-registered, and each is labelled with what its source
shows. The re-runs use R712's sandbox: a fresh interpreter under a fixed PYTHONHASHSEED, reads of the frozen baseline
redirected to the corpus under test, and every write kept out of the repository.

Re-runs:
  X1  R433's find-spot validation. The dossier graph that R433's LPA partitions gives every content-linked pair
      sharing a find-spot an extra +2.0 weight (W_FINDSPOT), so the "content-defined dossiers recover the physical
      deposits" lift is partly built in. R433 is re-run on the baseline, as committed and with W_FINDSPOT = 0, under
      hash seeds 0, 1 and 2.
  X2  R476's genre map on the current corpus. Its LIBATION class is assigned by support, so the Zakros ledgers
      mistagged "Stone vessel" were counted as libation texts (42 of the 44: ZA 17 and ZA 25 hold lacunae alone and
      were unclassifiable; recounted record by record for R742).
  X3  R479's livestock admin / cult split on the current corpus. Its "cult-support" head sit on the same Zakros
      ledgers.
Text corrections (read; source quoted in the results):
  T1  WHO / WHAT sealing systems. R467's own table puts multi-sign / PN words on 23.8% of roundels but 3.7% of nodules,
      so the paper's "personal names occur on 23.8% of roundels versus 3.7% of nodules" does not confirm "nodule = WHO".
      The nodule's "WHO" names the instrument's identity slot. Its bulk are category tags, a non-person stratum (R464,
      R567).
  T2  "Template C >= 0.95 at every computable site": R543 gives Phaistos 0.9455 [0.786, 1.000] (R529: 0.927; R548:
      0.923).
  T3  SA-RA2 "disbursement header": R506 left the direction untested; Reading Edition 5.1 reads "account-category
      heading (direction unresolved)".
  T4  Toponym anchors "corpus-internally secure": R466 grades PA-I-TO secure, but U-MI-NA-SI and SU-KI-RI-TA only
      probable.
  T5  -JE / -TE promotion gates. R625's paradigm gate fails -TE (p = 0.52) as well as -JE, and R627 could never have
      passed -JE (R688). The gates are uninformative, not negative.
  T6  R517's non-Linear-B comparand tests reused R508's gates: 39 of 66 cells had no comparand, so R688's relabelling
      (untested, not failed) applies.
  T7  "Textile is a null": the Astra review (A08) found cloth signs on four documents the census missed; open
      (REEVALUATION §6).
  T8  HT-Wa block structure: R566 found the catalogue numbering sorted by content, which voids the contiguity half.
      Hand-purity stands (R489).
  T9  KU-NI-SU is a cereal in the synopsis (R421) and a roster recipient in R703 / R708's HT 86 / HT 95 readings. The
      two readings are not reconciled; flagged.

Claim ceiling. Corrections of the programme's own statements and re-runs of its own code. No reading, value, name or
affiliation. Standard library only; deterministic (fixed seeds).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


r712 = _load("r712_for_r713", "analysis/r712_synopsis_recheck.py")
BASELINE, CURRENT = r712.BASELINE, r712.CURRENT
OUT_DIR = ROOT / "reports" / "r713"
OUT_JSON = OUT_DIR / "inventory_corrections.json"
OUT_RESULTS = ROOT / "analysis" / "r713_inventory_corrections_results.txt"
RUNS_DIR = Path(os.environ.get("LINA_R713_RUNS", ROOT / "data" / "intake" / "local" / "r713_runs"))
SEEDS = ("0", "1", "2")

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def text_sha(path: Path) -> str:
    """sha256 with CRLF read as LF, so a fingerprint is the same on every checkout (git's autocrlf rewrites the line
    endings of text files)."""
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def sandbox(script: Path, corpus: Path, tag: str, seed: str = "0") -> str:
    """Run `script` in R712's sandbox (cached by script, corpus and seed); return its results text ('' on failure)."""
    key = hashlib.sha256(f"{sha(script)}|{sha(corpus)}|{seed}".encode()).hexdigest()[:16]
    d = RUNS_DIR / f"{tag}__{seed}__{key}"
    if not (d / "manifest.json").exists():
        d.mkdir(parents=True, exist_ok=True)
        subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "analysis" / "r712_synopsis_recheck.py"), "--sandbox",
                        str(script), str(corpus), str(d)], cwd=str(ROOT),
                       env=dict(os.environ, PYTHONHASHSEED=seed), check=False)
    man = json.loads((d / "manifest.json").read_text(encoding="utf-8")) if (d / "manifest.json").exists() else {}
    res = [p for k, p in man.get("written", {}).items() if k.endswith("_results.txt")]
    return Path(res[0]).read_text(encoding="utf-8", errors="replace") if res and not man.get("error") else ""


def grab(pattern: str, text: str, cast=float):
    m = re.search(pattern, text, re.M)
    if not m:
        return None
    try:
        return cast(m.group(1))
    except ValueError:
        return m.group(1)


def x1_r433() -> dict:
    src = ROOT / "analysis" / "r433_archival_dossier_reconstruction.py"
    code = src.read_text(encoding="utf-8")
    assert code.count("W_FINDSPOT = 2.0") == 1
    RUNS_DIR.mkdir(parents=True, exist_ok=True)
    patched = RUNS_DIR / "r433_w_findspot_0.py"
    patched.write_text(code.replace("W_FINDSPOT = 2.0", "W_FINDSPOT = 0.0"), encoding="utf-8")
    lift = r"\(b\) LPA SUB-DOSSIER partition[\s\S]*?LIFT over base rate\s*:\s*([0-9.]+)x"
    share = r"\(b\) LPA SUB-DOSSIER partition[\s\S]*?same-find-spot pairs: \d+/\d+ = ([0-9.]+)%"
    pval = r"\(b\) LPA SUB-DOSSIER partition[\s\S]*?p\(>=obs\)=([0-9.]+)"
    committed = (ROOT / "analysis" / "r433_archival_dossier_reconstruction_results.txt").read_text(encoding="utf-8")
    out = {"committed": {"lift": grab(lift, committed), "share": grab(share, committed), "p": grab(pval, committed)},
           "as_committed": {}, "w_findspot_0": {}}
    for seed in SEEDS:
        for label, script in (("as_committed", src), ("w_findspot_0", patched)):
            t = sandbox(script, BASELINE, f"r433_{label}", seed)
            out[label][seed] = {"lift": grab(lift, t), "share": grab(share, t), "p": grab(pval, t)}
    return out


def x2_r476() -> dict:
    script = ROOT / "analysis" / "r476_document_genre_typology.py"
    out = {}
    for tag, corpus in (("baseline", BASELINE), ("current", CURRENT)):
        t = sandbox(script, corpus, f"r476_{tag}")
        out[tag] = {"zakros": grab(r"^\s*Zakros\s+N=(\d+\s+.*)$", t, str),
                    "libation_total": grab(r"^\s*LIBATION\s+(\d+)\s+[0-9.]+%", t),
                    "ledger_total": grab(r"^\s*LEDGER\s+(\d+)\s+[0-9.]+%", t)}
    return out


def x3_r479() -> dict:
    script = ROOT / "analysis" / "r479_livestock_gender_subsystem.py"
    out = {}
    for tag, corpus in (("baseline", BASELINE), ("current", CURRENT)):
        t = sandbox(script, corpus, f"r479_{tag}")
        out[tag] = {"cult_head": grab(r"counted on CULT supports \(stone vessels etc\): (\d+) head", t),
                    "cult_entries": grab(r"counted on CULT supports \(stone vessels etc\): \d+ head in (\d+) entries", t),
                    "za_cult_rows": len(re.findall(r"^\s+ZA\S+\s+\[cult/", t, re.M))}
    return out


def quote(rel: str, pattern: str) -> str | None:
    t = (ROOT / rel).read_text(encoding="utf-8", errors="replace")
    m = re.search(pattern, t, re.M)
    return " ".join(m.group(0).split())[:220] if m else None


TEXT = [
    ("T1", "WHO / WHAT sealing systems", "analysis/r467_roundel_what_grammar_results.txt",
     r"^PN/word %\s+[0-9.]+%\s+[0-9.]+%\s+[0-9.]+%",
     "Names are rarer on nodules (3.7%) than on roundels (23.8%). The nodule's 'WHO' names the identity slot, whose "
     "bulk are non-person category tags (R464, R567); 'personal names occur on 23.8% of roundels versus 3.7% of "
     "nodules' does not confirm 'nodule = WHO'."),
    ("T2", "Template C per site", "analysis/r543_minor_site_regimes_results.txt", r"^PH\s+\d+\s+\d+\s+\S+\s+0\.9455.*$",
     "Template C is 0.95-1.00 at HT, KH and ZA and 0.9455 [0.786, 1.000] at Phaistos (small N); not '>= 0.95 at every "
     "computable site'."),
    ("T3", "SA-RA2", "analysis/r506_adu_sara2_operator_tests_results.txt",
     r"SA-RA2\s+H-S2 commodity-disbursement header\s+SUPPORTED",
     "SA-RA2 is an HT-only, line-initial account-category heading. R506 supported a commodity-disbursement header "
     "(H-S2); after the Astra review, Reading Edition 5.1 leaves the direction unresolved."),
    ("T4", "Toponym anchors", "analysis/r466_toponym_geography_network_results.txt", r">> U-MI-NA-SI\s+= Amnisos\s+\[TOPONYM; PROBABLE\]",
     "PA-I-TO is a secure toponym anchor; U-MI-NA-SI and SU-KI-RI-TA are probable (R466), SE-TO-I-JA an ethnikon."),
    ("T5", "-JE / -TE promotion gates", "analysis/r625_suffix_paradigm_network_results.txt",
     r"^\s*paradigm p=0\.518\d+.*$",
     "The paradigm, uncertainty and productivity gates cannot decide -JE: R625's gate fails -TE (p = 0.52) as well, "
     "and R627 could never have passed -JE (R688). -JE stays a candidate; the gates are uninformative, not negative."),
    ("T6", "Non-LB comparand tests (R517)", "analysis/r517_nonlinb_comparand_tests_results.txt", r"family x candidate cells\s+: 66",
     "R517 reused R508's gates and 39 of its 66 cells had no comparand: its 'no reading passes' is untested, not "
     "failed (R688's relabelling applies)."),
    ("T7", "Textile null", "docs/REEVALUATION_2026_09.md", r"\*\*A08/A11 — confirmed as stated\.\*\*[^.]*\.",
     "'Textile is a null' is open: the Astra review (A08) found cloth signs on four documents the census missed."),
    ("T8", "HT-Wa block structure", "analysis/r566_target_370_results.txt", r"the bench ID numbering is CONTENT-SORTED[^\n]*",
     "Only the hand-purity half of R464's HT-Wa structure stands (R489); the block contiguity reflects content-sorted "
     "catalogue numbering (R566)."),
    ("T9", "KU-NI-SU", "analysis/r708_printed_edition_collation_results.txt", r"shared recipients: [^;]*KU-NI-SU[^;]*",
     "KU-NI-SU is 'a cereal' in the synopsis (R421) but a roster recipient in R703 / R708's HT 86 / HT 95 readings; "
     "the two readings are not reconciled (flag, no change of reading)."),
]


def fingerprint() -> str:
    """Everything the re-runs depend on; unchanged -> the committed re-runs are carried forward."""
    parts = [text_sha(Path(__file__)), text_sha(BASELINE), text_sha(CURRENT)] + [
        text_sha(ROOT / "analysis" / f) for f in ("r433_archival_dossier_reconstruction.py", "r476_document_genre_typology.py",
                                             "r479_livestock_gender_subsystem.py", "r712_synopsis_recheck.py")]
    return hashlib.sha256("|".join(parts).encode()).hexdigest()


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R713 -- CORRECTIONS FOUND BY THE ROUND INVENTORY (post hoc)")
    w("=" * 78)
    w()
    w("CLAIM CEILING: corrections of the programme's own statements and re-runs of its own code; no reading, value,")
    w("name or affiliation.")
    w()
    prev = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    fp = fingerprint()
    if prev.get("fingerprint") == fp:
        w(f"inputs unchanged (fingerprint {fp[:16]}...): the committed re-runs are carried forward")
        x1, x2, x3 = prev["X1"], prev["X2"], prev["X3"]
    else:
        x1, x2, x3 = x1_r433(), x2_r476(), x3_r479()
    w("X1  R433 -- does content alone recover the find-spot groups? (baseline; hash seeds 0, 1, 2)")
    c = x1["committed"]
    w(f"    committed:            lift {c['lift']}x  same-find-spot share {c['share']}%  p {c['p']}")
    for label, text in (("as_committed", "as committed:      "), ("w_findspot_0", "W_FINDSPOT = 0:    ")):
        for seed in SEEDS:
            r = x1[label][seed]
            w(f"    {text} seed {seed}  lift {r['lift']}x  same-find-spot share {r['share']}%  p {r['p']}")
    lifts0 = [x1["w_findspot_0"][s]["lift"] for s in SEEDS if x1["w_findspot_0"][s]["lift"] is not None]
    x1_retract = bool(lifts0) and max(lifts0) < 1.2
    w("    -> " + ("the validation is built in: without the find-spot weight, content alone does not recover the "
                   "deposits. The 1.87x claim is RETRACTED; the hub list (R471, R520) is unaffected."
                   if x1_retract else "the lift survives without the find-spot weight"))
    w()
    w("X2  R476 genre map, Zakros row and class totals")
    for tag in ("baseline", "current"):
        r = x2[tag]
        w(f"    {tag:<8} Zakros N={r['zakros']}")
        w(f"             LIBATION total {r['libation_total']}  LEDGER total {r['ledger_total']}")
    w()
    w("X3  R479 livestock on 'cult supports'")
    for tag in ("baseline", "current"):
        r = x3[tag]
        w(f"    {tag:<8} {r['cult_head']} head in {r['cult_entries']} entries; Zakros rows among them: {r['za_cult_rows']}")
    w()
    w("TEXT CORRECTIONS (read; source line quoted)")
    texts = []
    for tid, topic, rel, pat, fix in TEXT:
        q = quote(rel, pat)
        texts.append({"id": tid, "topic": topic, "source": rel, "quote": q, "correction": fix})
        w(f"  {tid} {topic}")
        w(f"      source {rel}: {q or '(pattern not found)'}")
        w(f"      correction: {fix}")
    w()
    w("Outputs:")
    w(f"  {OUT_JSON.relative_to(ROOT).as_posix()}")
    result = {"round": "r713", "post_hoc": True, "fingerprint": fp, "X1": x1, "X1_retract_1_87x": x1_retract,
              "X2": x2, "X3": x3, "text_corrections": texts,
              "input_hashes": {"baseline": sha(BASELINE), "current": sha(CURRENT)}}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
