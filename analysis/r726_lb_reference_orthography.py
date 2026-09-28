"""
R726 -- LINEAR B REFERENCE VALUES FOR R538's ORTHOGRAPHIC STANDARDISATION (reevaluation item D, part 2)
======================================================================================================

Why. R538 measured, for recurring Linear A words, how consistently they are spelled. Its measures are the share of
identical occurrence pairs within variant families, the share of families that vary and where they vary (final sign
only, medial, initial), and whether same-site spellings agree more than cross-site ones (the localism test,
p = 0.0017 on the variable multi-site families). Item D of the reevaluation (section 3) asks for Linear B, a
standardised administrative orthography of a known inflecting language, as the reference.

Method. R538's own source is executed unchanged except for three substitutions. Its input path points at a Linear B
corpus written in lineara.xyz's record format. Its output path points at a temporary file. Its syllabary gains the
Linear B signs Linear A lacks (JO, WO, WE, SO, NO, MO, PE, DO, QO, A2, A3, PTE, RO2, RA3, DWE, DWO, TWO).
Everything else runs exactly as for Linear A: the damage guards, the variant-family rule, the four index modes, the
3,000-draw document-permutation localism test and its seed.
  Data. The linearb.xyz inscription database (github.com/mwenge/linearb.xyz @ 84e0b00), the local research copy at
    LINA_LINEARB_JS that R723 used. It is never committed, and only counts and statistics are written.
  Damage, in Linear A's notation. R538's guards key on lineara.xyz's lacuna mark (U+1076B). The Linear B break and
    erasure tokens [ ] ⟦ ⟧ and the notes mut. and vest. become that mark. So do broken-off words (a leading or
    trailing hyphen) and words with an illegible sign (•): the mark is appended to them. The glyph array is rebuilt
    parallel to the transliteration.
  Size. Linear B has about ten times Linear A's multi-sign word tokens (13,152 against 1,381). Each of DRAWS draws
    takes Linear B documents in a seeded random order until their unbroken multi-sign tokens reach 1,381. The full
    corpus is run once.
  Fidelity. R538 executed the same way on its own Linear A input must reproduce its committed results file as a
    multiset of lines. The line order of one set-iterated listing depends on the string-hash seed, so the script
    runs itself under PYTHONHASHSEED=0.
Statistics. From each run's own variables: the clean pool (occurrences, types, anchors), anchored and variable
  families and their stream census, the four standardisation indices (M0 raw, M1 final-only pairs withheld, M2 final
  and initial withheld, M3 subscript-merged; pooled and family mean), the token share of family-majority spellings,
  and the localism tests (DELTA = within-site minus cross-site identical share, its permutation p).
Reading, fixed before any Linear B run. For each statistic, Linear A is WITHIN_LB when its value lies between the
  smallest and largest value of the size-matched Linear B draws, BELOW_LB or ABOVE_LB otherwise. The share of draws in
  which the upper-bound localism test reaches p < 0.05 is that test's power at Linear A's size for Linear B-strength
  localism.
Firewall: spelling statistics of two corpora. Nothing here is a reading, a phonetic value or an affiliation.
Standard library only; seeded, deterministic.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import random
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R538_PATH = ROOT / "analysis" / "r538_orthographic_standardization.py"
R538_RESULTS = ROOT / "analysis" / "r538_orthographic_standardization_results.txt"
CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
LB_JS = Path(os.environ.get("LINA_LINEARB_JS", ROOT / "data" / "intake" / "local" / "linearb_xyz" /
                            "LinearBInscriptions.js"))
LB_COMMIT = "84e0b00ec00292e7afd4f88315dd715b11666efb"
OUT_DIR = ROOT / "reports" / "r726"
OUT_JSON = OUT_DIR / "lb_reference_orthography.json"
OUT_RESULTS = ROOT / "analysis" / "r726_lb_reference_orthography_results.txt"
SEED, DRAWS, LA_MULTISIGN_TOKENS = 726, 20, 1381
LACUNA = "\U0001076B"
LB_EXTRA_SYLL = ("JO", "WO", "WE", "SO", "NO", "MO", "PE", "DO", "QO", "A2", "A3", "PTE", "RO2", "RA3", "DWE", "DWO",
                 "TWO")
DAMAGE_TOKENS = {"[", "]", "⟦", "⟧", "mut.", "vest."}
OUT_LINE = "OUT = BASE + '/analysis/r538_orthographic_standardization_results.txt'"
SRC_LINE = "SRC = BASE + '/data/lineara.xyz/inscriptions.json'"
SYLL_LINE = "SYLL |= {'RA' + SUB2, 'PA' + SUB3, 'TA' + SUB2, 'PU' + SUB2}"
LOCALISM = {"all_multisite|M0": "ALL multi-site anchored families (stable included)|M0",
            "variable_multisite|M0": "VARIABLE multi-site families (upper-bound test)|M0",
            "variable_firewalled|M1": "VARIABLE multi-site, inflection-firewalled|M1",
            "variable_subscript_merged|M3": "VARIABLE multi-site, subscript-merged|M3"}


def lf_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def run_r538(src_path: Path | None, extra_syll: tuple = ()) -> tuple[dict, str]:
    """Execute R538's source with its input (if given), output and syllabary substituted; return its namespace and
    its results text."""
    source = R538_PATH.read_text(encoding="utf-8")
    for line in (OUT_LINE, SRC_LINE, SYLL_LINE):
        assert source.count(line) == 1, line
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "r538.txt"
        source = source.replace(OUT_LINE, f"OUT = r'{out.as_posix()}'")
        if src_path is not None:
            source = source.replace(SRC_LINE, f"SRC = r'{src_path.as_posix()}'")
        if extra_syll:
            source = source.replace(SYLL_LINE, SYLL_LINE + f"\nSYLL |= {set(extra_syll)!r}")
        namespace = {"__name__": "r726_r538"}
        exec(compile(source, str(R538_PATH), "exec"), namespace)
        return namespace, out.read_text(encoding="utf-8")


def statistics(ns: dict) -> dict:
    families, n_var = ns["families"], ns["n_var"]
    streams = dict(ns["stream_cnt"])
    var_n = len(n_var)
    final_only = streams.get("INFL-AMBIG (final-only)", 0)
    out = {
        "clean_occurrences": len(ns["occurrences"]), "clean_types": len(ns["types"]), "anchor_types": len(ns["anchors"]),
        "families": len(families), "variable_families": var_n,
        "variable_share": var_n / len(families) if families else None,
        "final_only_share_of_variable": final_only / var_n if var_n else None,
        "streams": streams, "token_majority_share": ns["tok_majority"],
        "index": {mode: {"pooled": v[0], "family_mean": v[1], "family_median": v[2]}
                  for mode, v in ns["mode_results"].items()},
        "localism": {},
    }
    for key, label in LOCALISM.items():
        res = ns["site_results"].get(label)
        out["localism"][key] = None if res is None else {
            "delta": res[0], "null": res[1], "sd": res[2], "p_localism": res[3], "p_two_sided": res[4],
            "within_pairs": res[5], "cross_pairs": res[6], "families": res[7], "within_identical": res[8],
            "cross_identical": res[9]}
    return out


def load_linear_b() -> dict:
    spec = importlib.util.spec_from_file_location("r726_js", ROOT / "tools" / "lineara_js_to_json.py")
    tool = importlib.util.module_from_spec(spec)
    sys.modules["r726_js"] = tool
    spec.loader.exec_module(tool)
    return tool.extract_map(LB_JS.read_bytes().decode("utf-8"), "inscriptions", duplicate_policy="last")


def convert(word):
    """A Linear B transliterated word in lineara.xyz's notation; damage carries Linear A's lacuna mark."""
    if not isinstance(word, str):
        return word
    if word == "\r":
        return "\n"
    if word in DAMAGE_TOKENS:
        return LACUNA
    if "-" in word and (word.startswith("-") or word.endswith("-")):
        return word.strip("-").upper() + LACUNA
    if "•" in word:
        return word.replace("•", "").strip("-").upper() + LACUNA
    return word.upper() if any(c.isalpha() for c in word) and word != "\n" else word


def lb_records(inscriptions: dict, keys: list[str]) -> dict:
    out = {}
    for key in keys:
        rec = inscriptions[key]
        words = [convert(w) for w in (rec.get("transliteratedWords") or [])]
        out[key] = {"name": key, "site": rec.get("site", ""), "support": rec.get("support", ""),
                    "transliteratedWords": words,
                    "words": [LACUNA if isinstance(w, str) and LACUNA in w else w for w in words]}
    return out


def multisign(rec: dict) -> int:
    return sum(1 for w in rec.get("transliteratedWords") or []
               if isinstance(w, str) and "-" in w and not (w.startswith("-") or w.endswith("-")))


def placement(x, values):
    if x is None or not values:
        return None
    return "WITHIN_LB" if min(values) <= x <= max(values) else ("BELOW_LB" if x < min(values) else "ABOVE_LB")


def compare(la: dict, draws: list[dict]) -> dict:
    rows = {}
    scalar = {"variable_share": lambda s: s["variable_share"],
              "final_only_share_of_variable": lambda s: s["final_only_share_of_variable"],
              "token_majority_share": lambda s: s["token_majority_share"]}
    for mode in ("M0", "M1", "M2", "M3"):
        scalar[f"index_{mode}_pooled"] = (lambda m: lambda s: s["index"][m]["pooled"])(mode)
        scalar[f"index_{mode}_family_mean"] = (lambda m: lambda s: s["index"][m]["family_mean"])(mode)
    for key in LOCALISM:
        scalar[f"localism_{key}_delta"] = (lambda k: lambda s: s["localism"][k]["delta"] if s["localism"][k] else None)(key)
    for name, get in scalar.items():
        vals = sorted(v for v in (get(d) for d in draws) if v is not None)
        x = get(la)
        rows[name] = {"la": x, "lb_min": vals[0] if vals else None, "lb_median": vals[len(vals) // 2] if vals else None,
                      "lb_max": vals[-1] if vals else None, "lb_draws": len(vals), "placement": placement(x, vals)}
    tested = [d["localism"]["variable_multisite|M0"] for d in draws if d["localism"]["variable_multisite|M0"]]
    rows["localism_power"] = {"draws_testable": len(tested),
                              "draws_p_below_0.05": sum(t["p_localism"] < 0.05 for t in tested),
                              "draws": len(draws)}
    return rows


def compute() -> dict:
    # 0. fidelity: R538 on its own input
    ns_la, text_la = run_r538(None)
    committed = R538_RESULTS.read_text(encoding="utf-8").replace("\r\n", "\n").splitlines()
    reproduced = sorted(text_la.replace("\r\n", "\n").splitlines()) == sorted(committed)
    if not reproduced:
        raise SystemExit("FIDELITY FAIL: R538 no longer reproduces its committed results")
    la = statistics(ns_la)

    inscriptions = load_linear_b()
    keys = list(inscriptions)
    lb_meta = {"source": f"linearb.xyz @ {LB_COMMIT[:7]} LinearBInscriptions.js (local research copy, not committed)",
               "source_sha256": hashlib.sha256(LB_JS.read_bytes()).hexdigest(), "inscriptions": len(keys),
               "multisign_tokens": sum(multisign(inscriptions[k]) for k in keys)}
    with tempfile.TemporaryDirectory() as tmp:
        def run_on(sample_keys: list[str], name: str) -> dict:
            path = Path(tmp) / f"{name}.json"
            path.write_text(json.dumps(lb_records(inscriptions, sample_keys), ensure_ascii=False), encoding="utf-8")
            ns, _ = run_r538(path, LB_EXTRA_SYLL)
            stats = statistics(ns)
            stats["documents"] = len(sample_keys)
            stats["multisign_tokens"] = sum(multisign(inscriptions[k]) for k in sample_keys)
            return stats

        full = run_on(keys, "full")
        draws = []
        for i in range(DRAWS):
            order = list(keys)
            random.Random(SEED * 1000 + i).shuffle(order)
            sample, total = [], 0
            for k in order:
                if total >= LA_MULTISIGN_TOKENS:
                    break
                n = multisign(inscriptions[k])
                if n:
                    sample.append(k)
                    total += n
            draws.append(run_on(sample, f"draw{i}"))
    return {
        "round": "R726", "seed": SEED, "draws_n": DRAWS, "la_multisign_tokens": LA_MULTISIGN_TOKENS,
        "pythonhashseed": os.environ.get("PYTHONHASHSEED"),
        "inputs_sha256_lf": {"analysis/r538_orthographic_standardization.py": lf_sha256(R538_PATH),
                             "analysis/r538_orthographic_standardization_results.txt": lf_sha256(R538_RESULTS),
                             "data/lineara.xyz/inscriptions.json": lf_sha256(CORPUS)},
        "lb_extra_syllabograms": list(LB_EXTRA_SYLL), "fidelity": {"results_reproduced_as_line_multiset": reproduced},
        "linear_b": lb_meta, "linear_a": la, "linear_b_full": full, "linear_b_draws": draws,
        "comparison": compare(la, draws),
    }


def fmt(x, spec=".3f"):
    return "-" if x is None else format(x, spec)


def render(r: dict) -> str:
    la, full, c = r["linear_a"], r["linear_b_full"], r["comparison"]
    lines = [
        "R726 -- LINEAR B REFERENCE VALUES FOR R538's ORTHOGRAPHIC STANDARDISATION (item D, part 2)", "=" * 78, "",
        "FIREWALL: spelling statistics of two corpora; no reading, value or affiliation.", "",
        "0. INPUTS AND FIDELITY",
        f"  R538 executed on its own Linear A input reproduces its committed results (as a multiset of lines): "
        f"{r['fidelity']['results_reproduced_as_line_multiset']}",
        f"  Linear B: {r['linear_b']['source']}",
        f"  sha256 {r['linear_b']['source_sha256']}; {r['linear_b']['inscriptions']:,} inscriptions, "
        f"{r['linear_b']['multisign_tokens']:,} unbroken multi-sign tokens",
        f"  {r['draws_n']} draws matched to Linear A's {r['la_multisign_tokens']:,} multi-sign tokens; seed {r['seed']}; "
        f"PYTHONHASHSEED={r['pythonhashseed']}", "",
        "1. THE CLEAN POOL AND THE FAMILIES",
        "                          Linear A   LB full   LB@LA-size min / median / max",
    ]
    def pool_row(label, key):
        vals = sorted(d[key] for d in r["linear_b_draws"])
        lines.append(f"  {label:<24} {la[key]:>8}  {full[key]:>8}   {vals[0]} / {vals[len(vals) // 2]} / {vals[-1]}")
    for label, key in (("clean occurrences", "clean_occurrences"), ("clean types", "clean_types"),
                       ("anchor types (>=3)", "anchor_types"), ("anchored families", "families"),
                       ("variable families", "variable_families")):
        pool_row(label, key)
    lines.append(f"  streams, Linear A: {la['streams']}")
    lines.append(f"  streams, LB full : {full['streams']}")
    lines += ["", "2. STATISTICS AND THEIR PLACEMENT",
              "  statistic                                  Linear A   LB full   LB@LA-size min / median / max   placement"]
    for name, row in c.items():
        if name == "localism_power":
            continue
        fv = None
        if name.startswith("index_"):
            _, mode, *rest = name.split("_")
            fv = full["index"][mode]["pooled" if rest == ["pooled"] else "family_mean"]
        elif name.startswith("localism_"):
            key = name[len("localism_"):-len("_delta")]
            fv = full["localism"][key]["delta"] if full["localism"][key] else None
        else:
            fv = full[name]
        lines.append(f"  {name:<42} {fmt(row['la']):>8}  {fmt(fv):>8}   {fmt(row['lb_min'])} / {fmt(row['lb_median'])}"
                     f" / {fmt(row['lb_max'])}   {row['placement'] or '-'}")
    p = c["localism_power"]
    lines += ["", "3. THE LOCALISM TEST (variable multi-site families, mode M0)"]
    for label, s in (("Linear A", la), ("LB full", full)):
        t = s["localism"]["variable_multisite|M0"]
        lines.append(f"  {label:<9} " + ("not testable" if not t else
                     f"{t['families']} families; within {t['within_identical']:.3f} vs cross {t['cross_identical']:.3f}; "
                     f"DELTA {t['delta']:+.3f} (null {t['null']:+.3f} +/- {t['sd']:.3f}); p(localism) {t['p_localism']:.4f}"))
    lines.append(f"  LB@LA-size: testable in {p['draws_testable']}/{p['draws']} draws; p(localism) < 0.05 in "
                 f"{p['draws_p_below_0.05']}")
    return "\n".join(lines) + "\n"


def main() -> None:
    if os.environ.get("PYTHONHASHSEED") != "0":
        env = dict(os.environ, PYTHONHASHSEED="0")
        raise SystemExit(subprocess.call([sys.executable, str(Path(__file__).resolve())], env=env))
    sys.stdout.reconfigure(encoding="utf-8")
    if not LB_JS.exists():
        raise SystemExit(f"Linear B source not found: {LB_JS} (set LINA_LINEARB_JS)")
    report = compute()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    text = render(report)
    OUT_RESULTS.write_text(text, encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main()
