"""
R724 -- R518's THEONYM TEST, POSITIVE-CONTROLLED (post hoc)
===========================================================

Why. R518 tested 25 theonym and liturgical readings of the libation-formula words against R421's skeleton-match null
and passed none. R688 found only 3 of the 25 substantively testable (the three -DI-KI- words against Dikte, all
without a strict match) and showed the stack blind to two-syllable words and to exact homographs. Its power was
computed on simulated truths whose comparand is their own reading. No real theonym with a real comparand has been put
through it, which R688's rule requires before its negatives can be cited.

Method. Known theonyms are planted into R518 as candidates and run through its own code: R518's main() with its
CANDIDATES list replaced, the LA sign bag, the LA look-elsewhere counts and all eight gates unchanged.
  Controls. The Linear B theonyms with an established Classical Greek counterpart (Ventris and Chadwick,
    Documents in Mycenaean Greek, 2nd ed., glossary) whose spelling uses only signs R421 can read, so that each is a
    well-formed Linear A candidate. Each is a divine name, category NAME. The comparand is the Classical Attic form
    in the same case as the Linear B attestation (the nominative where nominative and dative are spelled alike),
    written in the syllabary by R718's rule (lb_spelling, fixed before this round and written without consulting the
    Linear B lexicon). That is the situation R518 models: a divine name in the syllabary against the form attested
    in another tradition. Here the tradition is the same language some 500 years later, the easiest case there is.
  Four more theonyms need a sign R421 cannot read (JO, WO, PE) and are listed, not run: e-nu-wa-ri-jo Enyalios,
    pa-ja-wo-ne Paiawon, di-wo-nu-so Dionysos, i-pe-me-de-ja Iphimedeia.
  Fidelity. R518's main() is first re-run on its own 25 candidates. Its rendered results must equal the committed
    results file (line endings aside), and the script stops if they do not.
Verdict. POWERED if at least 80 % of the controls pass every gate (R518's SUPPORTED); UNPOWERED otherwise. An
  UNPOWERED stack's negatives say nothing about the libation words and are relabelled untested (R688). The gate that
  rejects each control is reported.
Post hoc: designed after R518 was published. The claim is about the instrument, not about any Linear A word.
REEVALUATION section 3.A called this "planted theonym-like distributions". Planting real theonyms with their real
comparands is the direct version: the gates see nothing of a word but its signs and its comparand.
Standard library only; R518's own seeds.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R518_PATH = ROOT / "analysis" / "r518_libation_theonym_tests.py"
R518_RESULTS = ROOT / "analysis" / "r518_libation_theonym_tests_results.txt"
R718_PATH = ROOT / "analysis" / "r718_affiliation_null_controls.py"
OUT_DIR = ROOT / "reports" / "r724"
OUT_JSON = OUT_DIR / "theonym_positive_control.json"
OUT_RESULTS = ROOT / "analysis" / "r724_theonym_positive_control_results.txt"
POWER_BAR = 0.80

# (Linear B token, Classical Greek form in Latin letters, gloss, a Linear B attestation)
CONTROLS = [
    ("DI-WE", "dii", "Zeus, dative Diwei (Classical dative Dii)", "PY Tn 316"),
    ("E-RA", "hera", "Hera", "PY Tn 316"),
    ("PO-SE-DA-O", "poseidon", "Poseidon, nominative Poseidaon", "PY Es 653"),
    ("E-MA-A2", "hermei", "Hermes, dative Hermahai (Classical dative Hermei)", "PY Tn 316"),
    ("A-TA-NA-PO-TI-NI-JA", "athenapotnia", "Athana Potnia", "KN V 52"),
    ("E-RI-NU", "erinus", "Erinys", "KN Fp 1"),
    ("A-TE-MI-TO", "artemidos", "Artemis, genitive Artemitos (Classical genitive Artemidos)", "PY Es 650"),
    ("E-RE-U-TI-JA", "eileithuia", "Eileithyia (Eleuthia)", "KN Gg 705"),
    ("PO-TI-NI-JA", "potnia", "Potnia", "PY Fr 1235"),
]
NOT_READABLE = [("E-NU-WA-RI-JO", "Enyalios", "JO"), ("PA-JA-WO-NE", "Paiawon", "WO"),
                ("DI-WO-NU-SO", "Dionysos", "WO"), ("I-PE-ME-DE-JA", "Iphimedeia", "PE")]


def lf_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def run_r518(r518, candidates=None) -> list[dict]:
    """R518's main() on `candidates` (its own list if None); returns its per-candidate results, writes nothing."""
    captured = {}
    original_render, original_candidates = r518._render, r518.CANDIDATES
    r518._render = lambda results, *rest: captured.update(results=results, rest=rest)
    if candidates is not None:
        r518.CANDIDATES = candidates
    try:
        r518.main()
    finally:
        r518._render, r518.CANDIDATES = original_render, original_candidates
    return captured["results"], captured["rest"]


def classify(rec: dict) -> tuple[str, list[str]]:
    if rec.get("verdict", "").startswith("SUPPORTED"):
        return "PASS", []
    gates = rec.get("gates")
    if not gates:
        return "UNREADABLE_OR_NO_COMPARAND", []
    return "FAIL", [k for k, v in gates.items() if not v]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    # R518 alone first, so that its random stream is exactly the one it ran with
    r518 = load_module("r724_r518", R518_PATH)

    # 0. fidelity: R518 on its own candidates renders its committed results file
    results, rest = run_r518(r518)
    with tempfile.TemporaryDirectory() as tmp:
        out_saved = r518.OUT
        r518.OUT = Path(tmp) / "r518_rerun.txt"
        try:
            r518._render(results, *rest)
            rerun_text = r518.OUT.read_text(encoding="utf-8")
        finally:
            r518.OUT = out_saved
    committed_text = R518_RESULTS.read_text(encoding="utf-8").replace("\r\n", "\n")
    reproduced = rerun_text.replace("\r\n", "\n") == committed_text
    if not reproduced:
        raise SystemExit("FIDELITY FAIL: R518 no longer renders its committed results file")

    # 1. the controls, planted as candidates in R518's own tuple format
    r718 = load_module("r724_r718", R718_PATH)
    planted = []
    for token, greek, gloss, attestation in CONTROLS:
        comparand = r718.lb_spelling(greek).lower()
        planted.append((token, "THEONYM", comparand, f"{gloss} ~ Classical {greek}", "NAME",
                        f"R724 control ({attestation})", ""))
    control_results, _ = run_r518(r518, planted)
    rows = []
    for (token, greek, gloss, attestation), rec in zip(CONTROLS, control_results):
        outcome, failed = classify(rec)
        rows.append({
            "token": token, "classical": greek, "comparand": rec["proposed"], "gloss": gloss,
            "attestation": attestation, "reading": rec["reading"], "syllables": rec["n"],
            "status": rec["status"], "strict_match": rec["strict"], "loose_match": rec["loose"],
            "self_match": rec.get("circ_reason", "").startswith("comparand IS"),
            "pc_strict_null": rec["pc_strict"], "pool_strict_null": rec["pool_strict"],
            "outcome": outcome, "failed_gates": failed, "r518_verdict": rec["verdict"], "r518_why": rec["why"],
        })
    passed = sum(r["outcome"] == "PASS" for r in rows)
    power = passed / len(rows)
    report = {
        "round": "R724", "post_hoc": True, "power_bar": POWER_BAR,
        "inputs_sha256_lf": {"analysis/r518_libation_theonym_tests.py": lf_sha256(R518_PATH),
                             "analysis/r518_libation_theonym_tests_results.txt": lf_sha256(R518_RESULTS),
                             "analysis/r718_affiliation_null_controls.py": lf_sha256(R718_PATH)},
        "fidelity": {"r518_candidates": len(results), "results_file_reproduced": reproduced},
        "controls": rows, "not_readable": [{"token": t, "theonym": g, "sign": s} for t, g, s in NOT_READABLE],
        "passed": passed, "power": power, "verdict": "POWERED" if power >= POWER_BAR else "UNPOWERED",
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    text = render(report)
    OUT_RESULTS.write_text(text, encoding="utf-8", newline="\n")
    print(text)


def render(report: dict) -> str:
    lines = [
        "R724 -- R518's THEONYM TEST, POSITIVE-CONTROLLED (post hoc)", "=" * 78, "",
        "CLAIM CEILING: this round is about the instrument R518, not about any Linear A word. It reads nothing.", "",
        "0. FIDELITY",
        f"  R518's main() on its own {report['fidelity']['r518_candidates']} candidates renders its committed results "
        f"file: {report['fidelity']['results_file_reproduced']}", "",
        "1. KNOWN THEONYMS PLANTED AS CANDIDATES (Linear B spelling ~ Classical form, spelled by R718's rule)",
        "  token                 comparand           n  strict self  outcome  gates failed",
    ]
    for r in report["controls"]:
        lines.append(f"  {r['token']:<21} {r['comparand']:<19} {r['syllables']}  {'Y' if r['strict_match'] else 'N':>6} "
                     f"{'Y' if r['self_match'] else 'N':>4}  {r['outcome']:<7}  {', '.join(r['failed_gates']) or '-'}")
    lines += ["", "  not readable by R421's sign table, so not run: "
              + "; ".join(f"{x['token']} {x['theonym']} ({x['sign']})" for x in report["not_readable"]), "",
              "VERDICT",
              f"  {report['passed']} of {len(report['controls'])} known theonyms pass R518's gates "
              f"(power {report['power']:.2f}; bar {POWER_BAR}): {report['verdict']}"]
    if report["verdict"] == "UNPOWERED":
        lines.append("  R518's negatives ('0 of 25 theonym/liturgical readings') are relabelled UNTESTED: the stack")
        lines.append("  rejects true theonym equations within one language, so its rejections of the libation words")
        lines.append("  carry no information about whether those readings are true.")
    else:
        lines.append("  R518's substantive negatives stand as tested.")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    main()
