"""
R725 -- LINEAR B REFERENCE VALUES FOR R528's PHONOTACTIC STATISTICS (reevaluation item D, part 1)
=================================================================================================

Why. R528 describes Linear A's syllable stream: no vowel harmony (identity, back/front, height) and an OCP-like
deficit of identical onsets in adjacent syllables, both against three nulls; and strongly selective word edges.
Nothing says whether these are properties of a language or of the syllabary and its spelling rules. Item D of the
reevaluation (section 3) asks for Linear B, a known language in the same script family, as the reference.

Method. R528's own index engine (indices), null engine (null_run, with its three nulls: within-word order shuffle,
unigram resample, position-matched resample), positional test (positional_null) and verdict rule (verdict_word,
alpha 0.01), imported unchanged, with R_PERM = 2000 as in R528.
  Linear A. R528's own loader on the committed corpus: 763 word types, 1,074 tokens. Fidelity: the observed type
    rates and the positional distances must equal the values R528 printed.
  Linear B. The in-repo Linear B lexicon (data/external/zolden/lb_lexicon.tsv, the digitisation R687, R690 and R692
    use): types as listed, tokens as types repeated by their counts. R528's filters are applied (two or more signs, no
    *NN sign, every sign in the grid). The grid is R528's plus the Linear B signs Linear A lacks. The plain signs DO,
    JO, MO, NO, PE, QO, SO, WE and WO take their consonant and vowel. A2 is read as a variant of A, as R528 reads
    Linear A's subscript variants. A3 and AI are diphthongs, excluded from the vowel tests as R528 excludes AU.
  Size. Linear B has about four times Linear A's types. Each of DRAWS draws takes Linear A's type count (763) of Linear
    B types at random, and every statistic is computed on it exactly as on Linear A. The full lexicon is run once.
Statistics. R528's headline set:
  vowels (types): identity, back/front class, height, against each of the three nulls;
  consonants (types, words with an adjacent identical sign excluded): identical onset (the OCP test) against each
    null; same place with a different onset and identical-sign adjacency against the composition nulls;
  edges (tokens, words of three or more signs): the final-versus-medial distance of vowels and of onsets.
Reading, fixed before any Linear B run. For each statistic and null, Linear A is WITHIN_LB when its z lies between
  the smallest and largest z of the size-matched Linear B draws, and BELOW_LB or ABOVE_LB otherwise. The share of
  draws in which R528's verdict rule fires (DEFICIT or EXCESS) is the power R528 would have at Linear A's size for a
  Linear B-strength effect.
Firewall: a statement about the transliterated script stream in two corpora. It names no phoneme, value or affiliation.
Standard library only; seeded, deterministic.
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R528_PATH = ROOT / "analysis" / "r528_vowel_harmony_ocp.py"
R528_RESULTS = ROOT / "analysis" / "r528_vowel_harmony_ocp_results.txt"
CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
LB_LEXICON = ROOT / "data" / "external" / "zolden" / "lb_lexicon.tsv"
OUT_DIR = ROOT / "reports" / "r725"
OUT_JSON = OUT_DIR / "lb_reference_phonotactics.json"
OUT_RESULTS = ROOT / "analysis" / "r725_lb_reference_phonotactics_results.txt"
SEED, DRAWS = 725, 20
NULLS = (("NULL-1", "shuffle"), ("NULL-2", "unigram"), ("NULL-3", "positional"))
HEADLINE = [("vid", "V identity", ("NULL-1", "NULL-2", "NULL-3")),
            ("vbf", "V back/front class", ("NULL-1", "NULL-2", "NULL-3")),
            ("vht", "V height class", ("NULL-1", "NULL-2", "NULL-3")),
            ("cid_nr", "C identical onset (OCP)", ("NULL-1", "NULL-2", "NULL-3")),
            ("cpd_nr", "C same place, other onset", ("NULL-2", "NULL-3")),
            ("sid", "identical sign adjacency", ("NULL-2", "NULL-3"))]
# what R528 printed for Linear A (analysis/r528_vowel_harmony_ocp_results.txt, sections 7 and 10)
R528_PRINTED = {"types": 763, "tokens": 1074, "vid": 0.2760, "vbf": 0.5225, "vht": 0.3626, "cid_nr": 0.0506,
                "cpd_nr": 0.3539, "sid": 0.0205, "tvd_vowel": 0.1726, "tvd_onset": 0.1661}
LB_EXTRA = {"DO": ("d", "o"), "JO": ("j", "o"), "MO": ("m", "o"), "NO": ("n", "o"), "PE": ("p", "e"),
            "QO": ("q", "o"), "SO": ("s", "o"), "WE": ("w", "e"), "WO": ("w", "o"),
            "A2": ("", "a"), "A3": ("", "ai"), "AI": ("", "ai")}


def lf_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def load_r528():
    spec = importlib.util.spec_from_file_location("r725_r528", R528_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules["r725_r528"] = module
    spec.loader.exec_module(module)
    module.INSCR_PATH = str(CORPUS)          # the committed corpus, wherever the repository is checked out
    return module


R528 = load_r528()
LB_SIGNDEF = {**R528.SIGNDEF, **LB_EXTRA}


def to_word(ws: str, table: dict) -> list:
    return [table[p] + (p,) for p in ws.split("-")]


def lb_words() -> tuple[list[str], Counter, Counter]:
    """Linear B word strings under R528's filters, with their token counts, and an exclusion census."""
    counts, census = Counter(), Counter()
    with LB_LEXICON.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            word = row["word"].strip()
            if not re.fullmatch(r"[a-z0-9*]+(-[a-z0-9*]+)*", word):
                census["malformed"] += 1
                continue
            parts = [p.upper() for p in word.split("-")]
            if any("*" in p for p in parts):
                census["*NN-bearing (excluded)"] += 1
            elif len(parts) < 2:
                census["1-sign (excluded)"] += 1
            elif not all(p in LB_SIGNDEF for p in parts):
                census["sign outside the grid (excluded)"] += 1
            else:
                census["INCLUDED"] += 1
                counts["-".join(parts)] += int(row["count"] or 1)
    return sorted(counts), counts, census


def block(type_words: list, token_words: list | None, rng: random.Random) -> dict:
    """R528's headline statistics on one word set: each null in turn (R528's order), then the edges."""
    out = {"types": len(type_words)}
    pool = [s for wd in type_words for s in wd]
    for label, mode in NULLS:
        pl = R528.pos_pools(type_words) if mode == "positional" else (pool if mode == "unigram" else None)
        res, npair, _ = R528.null_run(type_words, mode, rng, pool=pl)
        for key, _, nulls in HEADLINE:
            if label not in nulls:
                continue
            obs, mu, sd, p_hi, p_lo = res[key]
            out[f"{key}|{label}"] = {"obs": obs, "null": mu, "sd": sd, "z": (obs - mu) / sd if sd > 0 else None,
                                     "p_hi": p_hi, "p_lo": p_lo, "n": npair[key],
                                     "verdict": R528.verdict_word(res, key)}
    if token_words is not None:
        pos = R528.positional_null(token_words, rng)
        out["tvd_vowel"] = {"obs": pos[2], "p": pos[3]}
        out["tvd_onset"] = {"obs": pos[4], "p": pos[5]}
        out["tokens"] = len(token_words)
    return out


def compute() -> dict:
    # Linear A, R528's own loader
    tokens, census_la, _ = R528.load_corpus()
    la_tok = [R528.to_word(ws) for ws, _, _ in tokens]
    la_typ = [R528.to_word(ws) for ws in sorted({ws for ws, _, _ in tokens})]
    la = block(la_typ, la_tok, random.Random(SEED))
    fidelity = {"types": len(la_typ) == R528_PRINTED["types"], "tokens": len(la_tok) == R528_PRINTED["tokens"]}
    for key in ("vid", "vbf", "vht", "cid_nr", "cpd_nr", "sid"):
        null = "NULL-2" if key in ("cpd_nr", "sid") else "NULL-1"
        fidelity[key] = round(la[f"{key}|{null}"]["obs"], 4) == R528_PRINTED[key]
    fidelity["tvd_vowel"] = round(la["tvd_vowel"]["obs"], 4) == R528_PRINTED["tvd_vowel"]
    fidelity["tvd_onset"] = round(la["tvd_onset"]["obs"], 4) == R528_PRINTED["tvd_onset"]
    if not all(fidelity.values()):
        raise SystemExit(f"FIDELITY FAIL: {fidelity}")

    # Linear B, the lexicon
    strings, counts, census_lb = lb_words()
    lb_typ = [to_word(ws, LB_SIGNDEF) for ws in strings]
    lb_tok = [to_word(ws, LB_SIGNDEF) for ws in strings for _ in range(counts[ws])]
    full = block(lb_typ, lb_tok, random.Random(SEED + 1))
    draws = []
    for i in range(DRAWS):
        rng = random.Random(SEED * 1000 + i)
        sample = rng.sample(strings, len(la_typ))
        typ = [to_word(ws, LB_SIGNDEF) for ws in sample]
        tok = [to_word(ws, LB_SIGNDEF) for ws in sample for _ in range(counts[ws])]
        draws.append(block(typ, tok, rng))
    return {
        "round": "R725", "seed": SEED, "draws_n": DRAWS, "r_perm": R528.R_PERM,
        "inputs_sha256_lf": {"analysis/r528_vowel_harmony_ocp.py": lf_sha256(R528_PATH),
                             "data/lineara.xyz/inscriptions.json": lf_sha256(CORPUS),
                             "data/external/zolden/lb_lexicon.tsv": lf_sha256(LB_LEXICON)},
        "fidelity": fidelity, "census_lb": dict(census_lb), "lb_types": len(strings), "lb_tokens": len(lb_tok),
        "linear_a": la, "linear_b_full": full, "linear_b_draws": draws, "comparison": compare(la, draws),
    }


def compare(la: dict, draws: list[dict]) -> dict:
    out = {}
    for key, _, nulls in HEADLINE:
        for label in nulls:
            k = f"{key}|{label}"
            zs = sorted(d[k]["z"] for d in draws if d[k]["z"] is not None)
            z = la[k]["z"]
            place = ("WITHIN_LB" if zs[0] <= z <= zs[-1] else "BELOW_LB" if z < zs[0] else "ABOVE_LB")
            fired = Counter(d[k]["verdict"].split()[0] for d in draws)
            out[k] = {"la_z": z, "lb_z_min": zs[0], "lb_z_median": zs[len(zs) // 2], "lb_z_max": zs[-1],
                      "placement": place, "la_verdict": la[k]["verdict"].split()[0],
                      "lb_verdicts": dict(sorted(fired.items()))}
    for key in ("tvd_vowel", "tvd_onset"):
        vals = sorted(d[key]["obs"] for d in draws)
        x = la[key]["obs"]
        out[key] = {"la": x, "lb_min": vals[0], "lb_median": vals[len(vals) // 2], "lb_max": vals[-1],
                    "placement": "WITHIN_LB" if vals[0] <= x <= vals[-1] else ("BELOW_LB" if x < vals[0] else "ABOVE_LB"),
                    "lb_draws_p_below_0.01": sum(d[key]["p"] < 0.01 for d in draws)}
    return out


def render(r: dict) -> str:
    la, full, cmp_ = r["linear_a"], r["linear_b_full"], r["comparison"]
    lines = [
        "R725 -- LINEAR B REFERENCE VALUES FOR R528's PHONOTACTIC STATISTICS (item D, part 1)", "=" * 78, "",
        "FIREWALL: the transliterated script stream of two corpora; no phoneme, value or affiliation is named.", "",
        "0. INPUTS AND FIDELITY",
        f"  Linear A: R528's loader, {la['types']} types / {la['tokens']} tokens; every printed R528 value reproduced: "
        f"{all(r['fidelity'].values())}",
        f"  Linear B: data/external/zolden/lb_lexicon.tsv, {r['lb_types']:,} types / {r['lb_tokens']:,} tokens after "
        f"R528's filters ({', '.join(f'{k} {v}' for k, v in sorted(r['census_lb'].items()))})",
        f"  {r['draws_n']} draws of {la['types']} Linear B types; R_PERM {r['r_perm']} per null; seed {r['seed']}", "",
        "1. THE HEADLINE STATISTICS (types; consonant tests exclude words with an adjacent identical sign)",
        "  statistic                   null    LA obs   LA z   LA verdict |  LB full obs  z     verdict |"
        "  LB@LA-size z min/median/max  verdicts fired  placement",
    ]
    for key, label, nulls in HEADLINE:
        for nl in nulls:
            k = f"{key}|{nl}"
            a, b, c = la[k], full[k], cmp_[k]
            fired = ", ".join(f"{v} {n}" for v, n in c["lb_verdicts"].items())
            lines.append(
                f"  {label:<27} {nl:<6} {a['obs']:.4f} {a['z']:+6.2f}  {a['verdict'].split()[0]:<8} | "
                f"{b['obs']:.4f} {b['z']:+6.2f}  {b['verdict'].split()[0]:<8} | "
                f"{c['lb_z_min']:+6.2f} {c['lb_z_median']:+6.2f} {c['lb_z_max']:+6.2f}  {fired:<22} {c['placement']}")
    lines += ["", "2. WORD EDGES (tokens, words of three or more signs; total-variation distance final vs medial)"]
    for key, label in (("tvd_vowel", "vowels"), ("tvd_onset", "onsets")):
        c = cmp_[key]
        lines.append(f"  {label:<7} LA {c['la']:.4f} (p {la[key]['p']:.4f}) | LB full {full[key]['obs']:.4f} "
                     f"(p {full[key]['p']:.4f}) | LB@LA-size {c['lb_min']:.4f} / {c['lb_median']:.4f} / "
                     f"{c['lb_max']:.4f}, p < 0.01 in {c['lb_draws_p_below_0.01']}/{r['draws_n']}  {c['placement']}")
    lines += ["", "READING (the rule fixed in the script header)"]
    for key, label, nulls in HEADLINE:
        for nl in nulls:
            c = cmp_[f"{key}|{nl}"]
            fired = sum(n for v, n in c["lb_verdicts"].items() if v in ("DEFICIT", "EXCESS"))
            lines.append(f"  {label:<27} {nl:<6} LA {c['la_verdict']:<8} {c['placement']:<9}; "
                         f"R528's rule fires in {fired}/{r['draws_n']} Linear B draws of Linear A's size")
    return "\n".join(lines) + "\n"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    report = compute()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    text = render(report)
    OUT_RESULTS.write_text(text, encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main()
