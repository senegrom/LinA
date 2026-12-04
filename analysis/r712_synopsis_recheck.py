"""
R712 -- THE WHOLE-CORPUS SYNOPSIS, RECHECKED
============================================

Question. STATE.md's core synthesis and FINDINGS.md's ROBUST / FRAGILE / NULL lists rest on rounds R458-R572, run on
the uncorrected baseline before the September 2026 reevaluation. Do those results still reproduce from their own
code, do they hold on the current corpus (R710: every adopted correction applied, including 711 syllabic tokens whose
glyph-only damage is now written into the transliteration), and does the synopsis quote them correctly?

Pre-registered design (written before any current-corpus run of these rounds was scored). Disclosure: during design,
one feasibility probe ran R478 on the current corpus; its entry-template C moved from 0.9925 to 0.9920 (915 -> 882
entries). No other current-corpus output was seen.
  Claims: CLAIMS below -- the quantitative headlines of the synopsis and the verdicts behind its null list, each tied
    to one source round and to quantities or verdict labels read from that round's results file by fixed patterns,
    with a criterion that states the claim and a tolerance for each number. Where the synopsis quotes a number, it is
    recorded ('synopsis') and compared with the source's committed value.
  Runs: each source round runs in a sandbox -- a fresh interpreter under PYTHONHASHSEED 0 in which every read of the
    frozen baseline is redirected to the corpus under test, every write inside the repository goes to a temporary
    folder, and deletions inside the repository are suppressed (nothing committed is touched) -- once on the baseline
    and once on the current corpus. A round that reads another source round's outputs reads that round's run on the
    same corpus; reads of other committed outputs are listed as baseline-derived inputs.
  Reproduction: on the baseline, every quantity must equal the value in the committed results file.
  Per claim, on the current corpus:
    HOLDS           the criterion is met, every verdict label is unchanged and every number is within tolerance;
    HOLDS_MOVED     the same, except that a number moved beyond its tolerance (the synopsis must carry the new value);
    FAILS           the criterion is not met, or a verdict label changed;
    NOT_REPRODUCED  the baseline run does not reproduce the committed values (the claim cannot be rechecked);
    RUN_FAIL        a run failed or a quantity could not be read.
  Text check: STALE_TEXT when the synopsis quotes a number that differs from its source's committed value.
Verdict rule (mechanical):
  SYNOPSIS_REVISED               any claim FAILS;
  SYNOPSIS_UNVERIFIED_IN_PART    otherwise, any claim NOT_REPRODUCED or RUN_FAIL;
  SYNOPSIS_HOLDS                 otherwise.
  STALE_TEXT flags and HOLDS_MOVED values are corrections to the synopsis's wording; they do not enter the verdict.

Also recorded (read, not rerun): for every null in the synopsis, whether its source round carried a positive control
or a power analysis (R688's rule: no negative result is citable without one); reports/r712/null_controls.tsv, compiled
by reading the source rounds' results (line citations in the table; three spot-checked by hand).

POST-HOC DIAGNOSTICS (written after the verdict was scored, when C10 failed and C21 / C28 could not be verified; they
do not alter the verdict): D1 r572's coverage counts over the actual lexical universe (its ledger divides by
hard-coded baseline denominators); D2 r572's ceiling against that universe; D3 r520's baseline rerun against its
committed numbers; D4 r564's *309 entries and their glyph damage; D5 the size of the lexical universe on each corpus.
Added later (R742, post hoc, read from the same cached runs): D6 r572's open-and-opaque residue on each corpus's own
core (r572 prints 228 - oo_moved, 228 being the baseline's core, hard-coded); D7 r552's printed order of archive sizes
under its survivorship correction (no claim carries it; C26 reads only the commodity ladder); D8 C12's two quantities
as r572 computes them (its v3 sign tally), beside the literal line of r572's header that C12's patterns match first.

Claim ceiling. Re-runs and re-reading of existing statistics; no reading, value, name or affiliation.
Standard library only; deterministic (fixed seeds throughout).
"""
from __future__ import annotations

import builtins
import hashlib
import io
import json
import math
import os
import pathlib
import re
import runpy
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
OUT_DIR = ROOT / "reports" / "r712"
OUT_JSON = OUT_DIR / "synopsis_recheck.json"
OUT_TSV = OUT_DIR / "claims.tsv"
NULL_CONTROLS = OUT_DIR / "null_controls.tsv"
OUT_RESULTS = ROOT / "analysis" / "r712_synopsis_recheck_results.txt"
# run cache: gitignored by default; LINA_R712_RUNS can move it (e.g. off a synced drive)
RUNS_DIR = Path(os.environ.get("LINA_R712_RUNS", ROOT / "data" / "intake" / "local" / "r712_runs"))
HARNESS = 1
PARALLEL = 3
HASH_SEED = "0"

N = r"(-?[0-9]+(?:\.[0-9]+)?(?:e-?[0-9]+)?)"   # a number

# post-hoc D6 / D7 (R742): fixed patterns on r572's, r559's and r552's results files. r572's own reproduction gates
# print the stream and the core of the corpus read ('[PASS] ...' on the baseline, '[FAIL] ... <<< got ...' elsewhere).
D6_STREAM = (r"\[(?P<st>PASS|FAIL)\] r559 stream: lex (?P<lex>\d+) / num (?P<num>\d+); repeated n-grams \d+"
             r"(?:\s+<<< got (?P<glex>\d+)/(?P<gnum>\d+)/\d+)?")
D6_CORE = (r"\[(?P<st>PASS|FAIL)\] r559 OO = (?P<tok>\d+) tokens / (?P<typ>\d+) types;[^\n<]*"
           r"(?:<<< got (?P<gtok>\d+)/(?P<gtyp>\d+))?")
D6_MOVED = r"-> (\d+) of the 228 OO tokens are no longer opaque"
D6_PRINTED = r"shrinks (\d+) -> (\d+) tokens \(([0-9.]+)% -> ([0-9.]+)% of"
D6_R559 = r"(\d+) tokens \((\d+) types\) are simultaneously OPEN"
D7_ROW = r"^\s*{a}\s+([0-9.]+)\s+([0-9.]+)\s+[0-9.]+x"
D7_OBSERVED = r"observed order : (.*?)\s*$"
D7_CORRECTED = r"corrected order: (.*?)\s+\[(.*?)\]"
D7_CLOSING = r"The archive-size ORDER is (UNCHANGED|CHANGED)"
D7_LEADER = r"^\s*(\S+)\s+.*\[LEADER MOVES: (.*?)\]"     # r552's Section 6(ii), the leading commodity per archive
# D8: r572's computed sign tally. 6c prints the share of sign occurrences that READ signs carry; the v3 SIGNS line the
# sign universe and its READ signs; the final V3 line divides the READ signs by a hard-coded 291 (script 2077-2078).
D8_SHARE = r"6c\. PRONOUNCEABILITY: v3 READ signs carry ([0-9.]+)% of sign occurrences"
D8_SIGNS = r"v3 SIGNS (\d+) = (\d+) READ \(([0-9.]+)%\)"
D8_FINAL = r"^\s*SIGNS\s+(\d+) = (\d+) READ \(([0-9.]+)%\); READ signs carry ([0-9.]+)% of occurrences"

# Each claim: id, the synopsis sentence it checks, the source round (analysis/<source>.py), quantities
# {name: (regex with one group, kind 'num' | 'label', tolerance for numbers)}, the criterion (a Python expression over
# the quantity names, evaluated on the current corpus), and the numbers the synopsis quotes.
CLAIMS = [
    {"id": "C01", "claim": "Admin entry template PN < CLASSIFIER < COMMODITY < NUMERAL is near-rigid (order-consistency "
                           "C = 0.992) against a permutation null",
     "source": "r478_admin_entry_template",
     "q": {"C_hoisted": (r"\[HOISTED \(logical entry\)\]\s*\n\s*entries used[^\n]*\n[^\n]*\n\s*C_obs = " + N, "num", 0.005),
           "C_raw": (r"\[RAW \(literal per-line\)\]\s*\n\s*entries used[^\n]*\n[^\n]*\n\s*C_obs = " + N, "num", 0.005),
           "entries": (r"\[HOISTED \(logical entry\)\]\s*\n\s*entries used \(>=2 ordering slots\) : " + N, "num", 50),
           "p": (r"\[HOISTED \(logical entry\)\][\s\S]*?one-sided p = " + N, "num", 0.001)},
     "criterion": "C_hoisted >= 0.95 and p <= 0.01", "synopsis": {"C_hoisted": "0.992"}},
    {"id": "C02", "claim": "The template predicts held-out entries at 99.3% (vs ~46% random)",
     "source": "r485_predictive_validation",
     "q": {"acc": (r"LEARNED-RULE exact-order acc\s*:\s*\d+/\d+ = " + N + "%", "num", 1.0),
           "random": (r"RANDOM-permutation baseline\s*:\s*" + N + "%", "num", 2.0)},
     "criterion": "acc >= 95 and acc - random >= 40", "synopsis": {"acc": "99.3", "random": "~46"}},
    {"id": "C03", "claim": "KU-RO = total: 16/26 = 61.5% of testable sections close, one-sided damage bound up to 80%",
     "source": "r547_damage_survivorship_audit",
     "q": {"closed_pct": (r"REPRODUCTION \(gate A\): \d+/\d+ = " + N + "% closed", "num", 2.0),
           "testable": (r"REPRODUCTION \(gate A\): \d+/" + N + " = ", "num", 2),
           "upper_pct": (r"\d+/\d+ = " + N + r"%\s+\(UPPER bound", "num", 2.0)},
     "criterion": "closed_pct >= 50", "synopsis": {"closed_pct": "61.5", "upper_pct": "80"}},
    {"id": "C04", "claim": "Exact closures: about 48% of testable KU-RO sections close exactly (residual 0)",
     "source": "r527_arithmetic_error_typology",
     "q": {"testable": (r"testable undamaged sections : " + N, "num", 2),
           "imperfect": (r"Imperfect sections \(residual != 0\)\s*: " + N, "num", 2)},
     "criterion": "(testable - imperfect) / testable >= 0.35", "synopsis": {"exact_pct": "~48"},
     "derived": {"exact_pct": "100 * (testable - imperfect) / testable"}},
    {"id": "C05", "claim": "KU-RO closure rate is FRAGILE / SMALL-N: 61.5% [40.7, 80.8] (direction secure, rate wide)",
     "source": "r489_robustness_audit",
     "q": {"point": (r"KU-RO closure rate\s+" + N + "%", "num", 2.0),
           "lo": (r"KU-RO closure rate\s+[0-9.]+% \[" + N + ",", "num", 3.0),
           "label": (r"KU-RO closure rate\s+[0-9.]+% \[[^\]]*\]\s+(\S[^\n]*?)\s*$", "label", None)},
     "criterion": "lo > 13.5", "synopsis": {"point": "61.5"}},
    {"id": "C06", "claim": "Libation pericope order-consistency C = 1.0 (robust in value, small N)",
     "source": "r489_robustness_audit",
     "q": {"C": (r"Libation order C\s+" + N, "num", 0.02),
           "label": (r"Libation order C\s+[0-9.]+ \[[^\]]*\]\s+(\S[^\n]*?)\s*$", "label", None)},
     "criterion": "C >= 0.95", "synopsis": {"C": "1.0"}},
    {"id": "C07", "claim": "Entry-template C is resampling-stable: 0.992 [0.984, 0.998] (ROBUST)",
     "source": "r489_robustness_audit",
     "q": {"C": (r"Admin entry C \(RAW\)\s+" + N, "num", 0.005),
           "lo": (r"Admin entry C \(RAW\)\s+[0-9.]+ \[" + N + ",", "num", 0.01),
           "label": (r"Admin entry C \(RAW\)\s+[0-9.]+ \[[^\]]*\]\s+(\S[^\n]*?)\s*$", "label", None)},
     "criterion": "lo >= 0.95", "synopsis": {"C": "0.992", "lo": "0.984"}},
    {"id": "C08", "claim": "Isolating-leaning typology: within-word MI gap 0.60 bits [0.51, 0.68] (ROBUST)",
     "source": "r489_robustness_audit",
     "q": {"gap": (r"Within-word MI gap \(bits\)\s+" + N, "num", 0.05),
           "lo": (r"Within-word MI gap \(bits\)\s+[0-9.]+ \[" + N + ",", "num", 0.05),
           "label": (r"Within-word MI gap \(bits\)\s+[0-9.]+ \[[^\]]*\] \(jack\)\s+(\S[^\n]*?)\s*$", "label", None)},
     "criterion": "lo > 0", "synopsis": {"gap": "0.60", "lo": "0.51"}},
    {"id": "C09", "claim": "Commodity-basket modularity Q = 0.21 [0.04, 0.47] is soft (FRAGILE / WIDE)",
     "source": "r489_robustness_audit",
     "q": {"Q": (r"Commodity-basket Q\s+" + N, "num", 0.03),
           "label": (r"Commodity-basket Q\s+[0-9.]+ \[[^\]]*\]\s+(\S[^\n]*?)\s*$", "label", None)},
     "criterion": "Q < 0.30", "synopsis": {"Q": "0.21"}},
    {"id": "C10", "claim": "Coverage v3, word types: 6.5% READ / 74.8% FUNCTION / 18.7% OPAQUE",
     "source": "r572_coverage_v3",
     "q": {"types": (r"^\s*TYPE\s+" + N, "num", 30),
           "read": (r"^\s*TYPE\s+\d+\s+\d+ \(\s*" + N + r"%\)", "num", 1.0),
           "func": (r"^\s*TYPE\s+\d+\s+\d+ \(\s*[0-9.]+%\)\s+\d+ \(\s*" + N + r"%\)", "num", 1.0),
           "opaque": (r"^\s*TYPE\s+\d+\s+\d+ \(\s*[0-9.]+%\)\s+\d+ \(\s*[0-9.]+%\)\s+\d+ \(\s*" + N + r"%\)", "num", 1.0)},
     "criterion": "read < 10 and func > 60", "synopsis": {"read": "6.5", "func": "74.8", "opaque": "18.7"}},
    {"id": "C11", "claim": "Coverage v3, lexical tokens: 15.9% READ / 68.1% FUNCTION / 16.0% OPAQUE",
     "source": "r572_coverage_v3",
     "q": {"tokens": (r"^\s*TOKEN\(lex\)\s+" + N, "num", 60),
           "read": (r"^\s*TOKEN\(lex\)\s+\d+\s+\d+ \(\s*" + N + r"%\)", "num", 1.0),
           "func": (r"^\s*TOKEN\(lex\)\s+\d+\s+\d+ \(\s*[0-9.]+%\)\s+\d+ \(\s*" + N + r"%\)", "num", 1.0),
           "opaque": (r"^\s*TOKEN\(lex\)\s+\d+\s+\d+ \(\s*[0-9.]+%\)\s+\d+ \(\s*[0-9.]+%\)\s+\d+ \(\s*" + N + r"%\)", "num", 1.0)},
     "criterion": "func > 50", "synopsis": {"read": "15.9", "func": "68.1", "opaque": "16.0"}},
    {"id": "C12", "claim": "Read signs carry 85.8% of sign occurrences (41.2% of signs read)",
     "source": "r572_coverage_v3",
     "q": {"share": (r"READ signs carry " + N + "% of occ", "num", 1.0),
           "read_signs_pct": (r"SIGNS\s+\d+ = \d+ READ \(" + N + r"%\)", "num", 1.0)},
     "criterion": "share > 80", "synopsis": {"share": "85.8", "read_signs_pct": "41.2"}},
    {"id": "C13", "claim": "The open-and-opaque residue is 210 tokens, 3.99% of the corpus",
     "source": "r572_coverage_v3",
     "q": {"residue": (r"shrinks \d+ -> " + N + " tokens", "num", 10),
           "residue_pct": (r"shrinks \d+ -> \d+ tokens \([0-9.]+% -> " + N + "% of", "num", 0.2)},
     "criterion": "residue_pct < 5", "synopsis": {"residue": "210", "residue_pct": "3.99"}},
    {"id": "C14", "claim": "Reachable ceiling: READ + FUNCTION <= 84.5% of types / 94.0% of tokens",
     "source": "r572_coverage_v3",
     "q": {"ceiling_types_pct": (r"ceiling READ\+FUNCTION <= \d+ types \(" + N + r"%\)", "num", 1.0),
           "ceiling_tokens_pct": (r"ceiling READ\+FUNCTION <= \d+ types \([0-9.]+%\) / " + N + "% of tokens", "num", 1.0)},
     "criterion": "True", "synopsis": {"ceiling_types_pct": "84.5", "ceiling_tokens_pct": "94.0"}},
    {"id": "C15", "claim": "95.5% of everything written is formula, names and numbers",
     "source": "r559_formulaicity_index",
     "q": {"formula_pct": (r"^\s*" + N + r"% of everything written is formula \+ names \+ numbers", "num", 1.0)},
     "criterion": "formula_pct >= 90", "synopsis": {"formula_pct": "95.5"}},
    {"id": "C16", "claim": "The corpus is diachronically flat: commodity differences are place (HT vs Khania chi2 ~148), "
                           "not time (early vs late chi2 ~20, permutation p ~0.16)",
     "source": "r458_diachronic_axis",
     "q": {"place_chi2": (r"HT-vs-Khania commodity chi2 = " + N, "num", 10),
           "time_chi2": (r"obs chi2=" + N + r"\s+perm-mean", "num", 3),
           "time_perm_p": (r"obs chi2=[0-9.]+\s+perm-mean=[0-9.]+\s+perm-sd=[0-9.]+\s+p_perm=" + N, "num", 0.05),
           "label": (r"A\. commodity-mix \(tablet\)\s+\|\s+(\S[^|]*?)\s+\|", "label", None)},
     "criterion": "place_chi2 > 3 * time_chi2 and time_perm_p > 0.05", "synopsis": {"place_chi2": "~148", "time_chi2": "~20"}},
    {"id": "C17", "claim": "Spelling is 75-90% standardized, with no certifiable site-localism",
     "source": "r538_orthographic_standardization",
     "q": {"m0": (r"M0\s+raw \(any difference = variation\)\s+" + N, "num", 0.03),
           "m1": (r"M1\s+inflection-firewalled \(pure FINAL-sign pairs withheld\)\s+" + N, "num", 0.03),
           "cert_p": (r"\[FORMULA-CERTIFIED families \(identity certain\) \| mode M0\][\s\S]*?p\(localism, within>cross\) = " + N,
                      "num", 0.1)},
     "criterion": "m0 >= 0.70 and cert_p > 0.05", "synopsis": {"m0": "~0.75"}},
    {"id": "C18", "claim": "No grammatical-number agreement: the isolating reading passed a falsifiable agreement test",
     "source": "r532_number_agreement_test",
     "q": {"family_hits": (r"per-family BH q<0\.05 hits \(form x numeral-class, all batteries\): " + N, "num", 0),
           "marker_bh": (r"tests=\d+\s+raw p<0\.05: \d+\s+BH q<0\.05: " + N, "num", 0)},
     "criterion": "family_hits == 0 and marker_bh == 0", "synopsis": {}},
    {"id": "C19", "claim": "No vowel harmony",
     "source": "r528_vowel_harmony_ocp",
     "q": {"identity": (r"V identity match \(v1==v2\)\s*:\s*(\S[^\n]*?)\s*$", "label", None),
           "cls": (r"V class match \{a,o,u\}\|\{e,i\}\s*:\s*(\S[^\n]*?)\s*$", "label", None),
           "height": (r"V height match \{i,u\}\|\{e,o\}\|\{a\}\s*:\s*(\S[^\n]*?)\s*$", "label", None)},
     "criterion": "True", "synopsis": {}},
    {"id": "C20", "claim": "No calendar", "source": "r522_calendar_temporal_test",
     "q": {"label": (r"^VERDICT: (\S[^.]*)\.", "label", None)}, "criterion": "True", "synopsis": {}},
    {"id": "C21", "claim": "No traceable cross-document transaction flow (the archive is independent snapshots)",
     "source": "r520_cross_document_linkage",
     "q": {"label": (r"VERDICT: (LARGELY NULL|NULL|[A-Z][A-Z ]+?) at the strict transaction level", "label", None)},
     "criterion": "True", "synopsis": {}},
    {"id": "C22", "claim": "No within-tablet entry-sort (quantity-sort rejected; commodity grouping supported)",
     "source": "r525_entry_ordering_conventions",
     "q": {"H1": (r"VERDICT H1 \(quantity-sort\): (\S[^\n]*?)\s*$", "label", None),
           "H2": (r"VERDICT H2 \(commodity-grouping\): (\S[^\n]*?)\s*$", "label", None),
           "H3": (r"VERDICT H3 \(roster-order\): (\S[^\n]*?)\s*$", "label", None),
           "H4": (r"VERDICT H4 \(personnel/commodity blocking\): (\S[^\n]*?)\s*$", "label", None)},
     "criterion": "True", "synopsis": {}},
    {"id": "C23", "claim": "Khania's tablets and roundels are parallel systems, not a receipt -> ledger pipeline",
     "source": "r555_khania_tablet_archive",
     "q": {"J": (r"full-type vocabulary overlap J=" + N, "num", 0.02),
           "p": (r"instrument-permutation P\(J<=obs\)=" + N, "num", 0.01)},
     "criterion": "J < 0.05 and p <= 0.01", "synopsis": {}},
    {"id": "C24", "claim": "The archive tracks documents, not individuals", "source": "r558_kiro_debtor_prosopography",
     "q": {"label": (r"VERDICT \(e\): (NO cross-document individual tracking|[A-Z][^.]*?)\.", "label", None)},
     "criterion": "True", "synopsis": {}},
    {"id": "C25", "claim": "The operator chancery is a Haghia Triada house practice, damage-robust (outside HT the "
                           "operators are essentially absent even when damage is matched)",
     "source": "r547_damage_survivorship_audit",
     "q": {"expected": (r"expected non-HT operator docs = " + N, "num", 5),
           "observed": (r"expected non-HT operator docs = [0-9.]+\s+observed = " + N, "num", 1)},
     "criterion": "expected >= 10 and observed <= expected / 5", "synopsis": {}},
    {"id": "C26", "claim": "Commodity ladder grain > oil > wine ~ figs ~ olives > aromatics > livestock survives "
                           "survivorship correction",
     "source": "r552_survivorship_corrected_economy",
     "q": {"rho_claimed": (r"corrected vs CLAIMED ladder: rho=\+?" + N, "num", 0.1),
           "p_claimed": (r"corrected vs CLAIMED ladder: rho=\+?[0-9.]+\s+exact perm p=" + N, "num", 0.02)},
     "criterion": "rho_claimed >= 0.7 and p_claimed < 0.05", "synopsis": {}},
    {"id": "C27", "claim": "Fractions: J = 1/2 and 1/8 are pinned by undamaged relations",
     "source": "r507_fraction_value_tests",
     "q": {"eighth": (r"^U\+10744\s+\d+\s+\d+\s+1/8\s+1/8\s+\d+\s+(\S+)", "label", None)},
     "criterion": "True", "synopsis": {}},
    {"id": "C28", "claim": "The *309 family is a muster-paradigm category head", "source": "r564_target_309family",
     "q": {"label": (r"^VERDICT: the \*309-family is a (\S[^\n]*?)(?:\s*--)?\s*$", "label", None)},
     "criterion": "True", "synopsis": {}},
    {"id": "C29", "claim": "The *815 family is a quantified vessel-class head group", "source": "r565_target_815family",
     "q": {"label": (r"^VERDICT: the \*815-family is a (\S[^\n]*?)\s*$", "label", None)},
     "criterion": "True", "synopsis": {}},
    {"id": "C30", "claim": "The sealing category tags KU / KA / RO / ZE are a non-person stratum",
     "source": "r567_target_whotags",
     "q": {"KU": (r"VERDICT H3 \(KU\): (\S[^\n]*?)\s*$", "label", None),
           "KA": (r"VERDICT H4 \(KA\): (\S[^\n]*?)\s*$", "label", None),
           "RO": (r"VERDICT H5 \(RO\): (\S[^\n]*?)\s*$", "label", None),
           "ZE": (r"VERDICT H6 \(ZE\): (\S[^\n]*?)\s*$", "label", None)},
     "criterion": "True", "synopsis": {}},
]

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def text_sha(path: Path) -> str:
    """sha256 with CRLF read as LF, so a fingerprint is the same on every checkout (git's autocrlf rewrites the line
    endings of text files)."""
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


# ----------------------------------------------------------------------------- sandbox (subprocess entry point)

def _sandbox_cli(script: str, corpus: str, outdir: str, upstream_json: str | None) -> None:
    """Run a legacy round with reads of the baseline redirected to `corpus`, writes inside the repository redirected
    to <outdir>/files/<relative path>, deletions and mkdirs inside the repository suppressed, and reads of listed
    upstream outputs redirected to their reruns. Writes <outdir>/manifest.json and <outdir>/stdout.txt."""
    root = os.path.normcase(os.path.realpath(ROOT))
    base = os.path.normcase(os.path.realpath(BASELINE))
    upstream = json.loads(Path(upstream_json).read_text(encoding="utf-8")) if upstream_json else {}
    upstream = {os.path.normcase(os.path.realpath(ROOT / k)): v for k, v in upstream.items()}
    files = os.path.join(outdir, "files")
    written, reads = {}, set()
    real_open = io.open
    make_dir = os.makedirs  # the sandbox's own folders are created with the unpatched call

    def norm(p):
        return os.path.normcase(os.path.realpath(os.fspath(p)))

    def inside(p):
        return p == root or p.startswith(root + os.sep)

    def target(file, mode):
        if not isinstance(file, (str, bytes, os.PathLike)):
            return file
        p = norm(file)
        if any(c in mode for c in "wax+"):
            if inside(p):
                t = os.path.join(files, os.path.relpath(p, root))
                make_dir(os.path.dirname(t), exist_ok=True)
                written[p] = t
                return t
            return file
        if p == base:
            return corpus
        if p in written:
            return written[p]
        if p in upstream:
            reads.add(os.path.relpath(p, root))
            return upstream[p]
        if inside(p):
            reads.add(os.path.relpath(p, root))
        return file

    def patched_open(file, mode="r", *a, **k):
        return real_open(target(file, mode), mode, *a, **k)

    builtins.open = patched_open
    io.open = patched_open
    real_makedirs, real_mkdir, real_unlink = os.makedirs, pathlib.Path.mkdir, pathlib.Path.unlink
    os.makedirs = lambda name, *a, **k: None if inside(norm(name)) else real_makedirs(name, *a, **k)
    pathlib.Path.mkdir = lambda self, *a, **k: None if inside(norm(self)) else real_mkdir(self, *a, **k)
    pathlib.Path.unlink = lambda self, *a, **k: None if inside(norm(self)) else real_unlink(self, *a, **k)
    for mod, name in ((os, "remove"), (os, "unlink"), (shutil, "rmtree"), (os, "replace"), (os, "rename")):
        real = getattr(mod, name)
        setattr(mod, name, (lambda real: lambda p, *a, **k: None if inside(norm(p)) else real(p, *a, **k))(real))
    sys.argv = [script]
    sys.path.insert(0, os.path.dirname(os.path.abspath(script)))
    log = real_open(os.path.join(outdir, "stdout.txt"), "w", encoding="utf-8")
    sys.stdout = log
    err = None
    try:
        runpy.run_path(script, run_name="__main__")
    except SystemExit as e:
        err = None if e.code in (0, None) else f"SystemExit {e.code}"
    except BaseException:  # noqa: BLE001 -- recorded in the manifest
        import traceback
        err = traceback.format_exc()[-3000:]
    sys.stdout = sys.__stdout__
    log.close()
    with real_open(os.path.join(outdir, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump({"written": {os.path.relpath(k, root).replace(os.sep, "/"): v for k, v in written.items()},
                   "reads": sorted(r.replace(os.sep, "/") for r in reads), "error": err}, fh, indent=1)


# ----------------------------------------------------------------------------- runs

def run_key(script: str, corpus: Path, upstream: dict) -> str:
    parts = [sha256(ROOT / "analysis" / f"{script}.py"), sha256(corpus), f"harness={HARNESS}", HASH_SEED]
    parts += [f"{k}={sha256(v)}" for k, v in sorted(upstream.items())]
    return hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()[:20]


def run_batch(jobs: list[tuple]) -> dict:
    """jobs: (script, tag, corpus, upstream {rel path: file}). Runs pending jobs in sandboxes, `PARALLEL` at a time
    (children inherit this process's priority class); returns {(script, tag): run record}."""
    RUNS_DIR.mkdir(parents=True, exist_ok=True)
    done, pending, running = {}, [], []
    for script, tag, corpus, upstream in jobs:
        d = RUNS_DIR / f"{script}__{tag}__{run_key(script, corpus, upstream)}"
        if (d / "manifest.json").exists():
            done[(script, tag)] = {"dir": str(d), **json.loads((d / "manifest.json").read_text(encoding="utf-8"))}
        else:
            pending.append((script, tag, corpus, upstream, d))
    env = dict(os.environ, PYTHONHASHSEED=HASH_SEED)
    while pending or running:
        while pending and len(running) < PARALLEL:
            script, tag, corpus, upstream, d = pending.pop(0)
            if d.exists():
                shutil.rmtree(d)
            d.mkdir(parents=True)
            up = d / "upstream.json"
            up.write_text(json.dumps({k: str(v) for k, v in upstream.items()}), encoding="utf-8")
            cmd = [sys.executable, "-X", "utf8", str(Path(__file__).resolve()), "--sandbox",
                   str(ROOT / "analysis" / f"{script}.py"), str(corpus), str(d), str(up)]
            proc = subprocess.Popen(cmd, cwd=str(ROOT), env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            running.append((proc, script, tag, d, time.time()))
        time.sleep(3)
        for item in list(running):
            proc, script, tag, d, t0 = item
            if proc.poll() is None:
                continue
            running.remove(item)
            err = proc.stderr.read().decode("utf-8", "replace")
            man = d / "manifest.json"
            if not man.exists():
                man.write_text(json.dumps({"written": {}, "reads": [], "error": f"sandbox failed: {err[-2000:]}"}),
                               encoding="utf-8")
            done[(script, tag)] = {"dir": str(d), **json.loads(man.read_text(encoding="utf-8"))}
            print(f"    [run] {script} {tag}: {time.time() - t0:.0f} s"
                  + (" ERROR" if done[(script, tag)]["error"] else ""), flush=True)  # stdout only, not the transcript
    return done


def rel_error(err: str | None) -> str:
    """A run's traceback with the checkout's absolute path cut off before analysis/ or tools/, so that the report does
    not depend on where the repository lives."""
    return re.sub(r'File "[^"]*?[\\/](analysis|tools)[\\/]', r'File "\1/', err or "")


def results_text(run: dict | None, script: str) -> str | None:
    if not run:
        return None
    path = run.get("written", {}).get(f"analysis/{script}_results.txt")
    return Path(path).read_text(encoding="utf-8", errors="replace") if path and Path(path).exists() else None


# ----------------------------------------------------------------------------- extraction and evaluation

def extract(text: str | None, spec: tuple):
    if text is None:
        return None
    pattern, kind, _ = spec
    m = re.search(pattern, text, re.M)
    if not m:
        return None
    v = m.group(1).strip()
    if kind == "num":
        try:
            return float(v)
        except ValueError:
            return None
    return " ".join(v.split())


def values(claim: dict, text: str | None) -> dict:
    vals = {k: extract(text, spec) for k, spec in claim["q"].items()}
    for k, expr in claim.get("derived", {}).items():
        try:
            vals[k] = eval(expr, {"__builtins__": {}}, dict(vals))  # noqa: S307 -- fixed expressions in this file
        except Exception:  # noqa: BLE001
            vals[k] = None
    return vals


def quote_ok(value: float, quoted: str) -> bool:
    """Does `value` round to the number the synopsis quotes? Exact quotes allow half a unit of their last digit;
    '~' quotes allow 10 %."""
    q = quoted.lstrip("~")
    if quoted.startswith("~"):
        return abs(value - float(q)) <= 0.10 * abs(float(q))
    decimals = len(q.split(".")[1]) if "." in q else 0
    return abs(value - float(q)) <= 0.5 * 10 ** -decimals + 1e-9


def same(a, b) -> bool:
    if isinstance(a, float) and isinstance(b, float):
        return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)
    return a == b


def evaluate(claim: dict, committed: dict, base: dict, cur: dict, run_errors: list) -> dict:
    row = {"id": claim["id"], "claim": claim["claim"], "source": claim["source"], "committed": committed,
           "baseline_rerun": base, "current": cur, "run_errors": run_errors}
    missing_committed = [k for k, v in committed.items() if v is None]
    stale = {}
    for k, quoted in claim.get("synopsis", {}).items():
        c = committed.get(k)
        if isinstance(c, float) and not quote_ok(c, quoted):
            stale[k] = {"synopsis": quoted, "source": c}
    row["stale_text"] = stale
    if missing_committed:
        row["status"] = "RUN_FAIL"
        row["why"] = f"pattern finds nothing in the committed results: {missing_committed}"
        return row
    if run_errors and (base is None or any(v is None for v in base.values())):
        row["status"], row["why"] = "RUN_FAIL", "the baseline run failed"
        return row
    not_repro = [k for k in committed if not same(committed[k], base.get(k))]
    if not_repro:
        row["status"], row["why"] = "NOT_REPRODUCED", f"baseline rerun differs on {not_repro}"
        return row
    if cur is None or any(v is None for v in cur.values()):
        row["status"] = "RUN_FAIL"
        row["why"] = "the current-corpus run failed or a quantity is missing: " + str(
            [k for k, v in (cur or {}).items() if v is None] or run_errors)
        return row
    try:
        ok = bool(eval(claim["criterion"], {"__builtins__": {}, "abs": abs, "min": min, "max": max}, dict(cur)))  # noqa: S307
    except Exception as e:  # noqa: BLE001
        row["status"], row["why"] = "RUN_FAIL", f"criterion could not be evaluated: {e}"
        return row
    labels_changed = [k for k, spec in claim["q"].items() if spec[1] == "label" and cur[k] != committed[k]]
    moved = []
    for k, spec in claim["q"].items():
        if spec[1] == "num" and abs(cur[k] - committed[k]) > spec[2]:
            moved.append(k)
    if not ok or labels_changed:
        row["status"] = "FAILS"
        row["why"] = ("criterion not met" if not ok else "") + (f"; labels changed: {labels_changed}" if labels_changed else "")
    elif moved:
        row["status"], row["why"] = "HOLDS_MOVED", f"moved beyond tolerance: {moved}"
    else:
        row["status"], row["why"] = "HOLDS", ""
    return row


def post_hoc(runs_meta: dict) -> dict:
    """POST-HOC DIAGNOSTICS (written after the verdict was scored; they do not alter it). Each reads the cached run
    outputs: (D1) r572's coverage counts over the corpus's actual lexical universe (its ledger divides by hard-coded
    baseline denominators); (D2) r572's ceiling against that universe; (D3) r520's baseline rerun against its
    committed numbers (string-hash order) and its verdict in both runs; (D4) r564's *309 entries and their glyph
    damage; (D5) the size of the lexical universe on each corpus (r559's reproduction gates). Added in R742, post
    hoc: (D6) r572's open-and-opaque residue on each corpus's own core, by r572's recipe (core - oo_moved over
    everything written), next to the figure r572 prints from its hard-coded 228; (D7) r552's printed order of archive
    sizes under its survivorship correction, its label and the margin between the pooled remainder REST and Khania;
    (D8) C12's two quantities as r572 computes them, beside the literal line that C12's patterns read first."""
    def text(s, which):
        d = runs_meta.get(s, {}).get(f"{which}_dir")
        p = Path(d) / "files" / "analysis" / f"{s}_results.txt" if d else None
        return p.read_text(encoding="utf-8", errors="replace") if p and p.exists() else ""

    out = {}
    cur572 = text("r572_coverage_v3", "current")
    counts = {}
    for key, pat in (("types", r"^\s*TYPE\s+\d+\s+(\d+) \([^)]*\)\s+(\d+) \([^)]*\)\s+(\d+) \("),
                     ("tokens", r"^\s*TOKEN\(lex\)\s+\d+\s+(\d+) \([^)]*\)\s+(\d+) \([^)]*\)\s+(\d+) \(")):
        m = re.search(pat, cur572, re.M)
        if m:
            r, f, o = (int(x) for x in m.groups())
            n = r + f + o
            counts[key] = {"read": r, "function": f, "opaque": o, "total": n,
                           "shares_pct": [round(100 * r / n, 1), round(100 * f / n, 1), round(100 * o / n, 1)]}
    out["D1_coverage_actual_denominators"] = counts
    m = re.search(r"ceiling READ\+FUNCTION <= (\d+) types", cur572)
    out["D2_ceiling"] = {"ceiling_types_claimed": int(m.group(1)) if m else None,
                         "current_type_universe": counts.get("types", {}).get("total"),
                         "valid": bool(m and counts.get("types") and int(m.group(1)) <= counts["types"]["total"])}
    base520, cur520 = text("r520_cross_document_linkage", "baseline"), text("r520_cross_document_linkage", "current")
    committed520 = (ROOT / "analysis" / "r520_cross_document_linkage_results.txt").read_text(encoding="utf-8", errors="replace")
    pat = r"PN\+comm\+qty\s+deg-presv\s+\d+\s+[0-9.]+\s+[0-9.]+\s+[0-9.]+\s+([0-9.e-]+)"
    vpat = r"VERDICT:\s+(LARGELY NULL|NULL)\s+at\s+the\s+strict"
    out["D3_r520"] = {"committed_p": (re.search(pat, committed520) or [None, None])[1],
                      "baseline_rerun_p": (re.search(pat, base520) or [None, None])[1],
                      "verdict_committed": (re.search(vpat, committed520) or [None, None])[1],
                      "verdict_baseline_rerun": (re.search(vpat, base520) or [None, None])[1],
                      "verdict_current": (re.search(vpat, cur520) or [None, None])[1]}
    base564, cur564 = text("r564_target_309family", "baseline"), text("r564_target_309family", "current")
    entries = re.findall(r"^\s+L\d\d \S.*$", base564, re.M)
    out["D4_r564"] = {"entries_on_TY2": len(entries),
                      "entries_with_glyph_damage": sum("[dam]" in e for e in entries),
                      "current_verdict": (re.search(r"^VERDICT: (the registered adjudication rule was NOT met|the \*309-family is a [^\n-]+)",
                                                    cur564, re.M) or [None, None])[1]}
    cur559 = text("r559_formulaicity_index", "current")
    m1 = re.search(r"D1 lexical tokens 3591 / types 1237 / numerals 1675\s+<<< got (\d+)/(\d+)/(\d+)", cur559)
    m2 = re.search(r"r547 D1 drops: 19 lexical \+ 30 numeral damaged tokens\s+<<< got (\d+)/(\d+)", cur559)
    current = {}
    if m1:
        current.update(lexical_tokens=int(m1.group(1)), types=int(m1.group(2)), numerals=int(m1.group(3)))
    if m2:
        current["damaged_lexical_dropped"] = int(m2.group(1))
    out["D5_lexical_universe"] = {"baseline": {"lexical_tokens": 3591, "types": 1237, "numerals": 1675,
                                               "damaged_lexical_dropped": 19}, "current": current or None}

    def residue(which):
        """r572's recipe on the corpus's own core: r572 prints 'shrinks 228 -> N' with N = 228 - oo_moved (228 is the
        baseline's core, hard-coded); its gate 'r559 OO' prints the core of the corpus read, and its gate 'r559
        stream' the lexical tokens and numerals whose sum is r572's 'everything written'."""
        t572, t559 = text("r572_coverage_v3", which), text("r559_formulaicity_index", which)
        st, oo = re.search(D6_STREAM, t572), re.search(D6_CORE, t572)
        mv, pr, c559 = re.search(D6_MOVED, t572), re.search(D6_PRINTED, t572), re.search(D6_R559, t559)
        if not (st and oo and mv and pr):
            return None
        lex, num = ((int(st["glex"]), int(st["gnum"])) if st["st"] == "FAIL" else (int(st["lex"]), int(st["num"])))
        tok, typ = ((int(oo["gtok"]), int(oo["gtyp"])) if oo["st"] == "FAIL" else (int(oo["tok"]), int(oo["typ"])))
        moved, allw = int(mv.group(1)), lex + num
        res = tok - moved
        return {"core_tokens": tok, "core_types": typ,
                "core_tokens_r559": int(c559.group(1)) if c559 else None, "oo_moved": moved,
                "everything_written": allw, "residue": res, "residue_pct": round(100.0 * res / allw, 2),
                "criterion_met": 100.0 * res / allw < 5,
                "printed_residue": int(pr.group(2)), "printed_pct": float(pr.group(4))}
    out["D6_residue_own_core"] = {"baseline": residue("baseline"), "current": residue("current")}

    def order552(which):
        """r552's Section 6(i): the observed and corrected order of the six archive groups, the label printed after
        the corrected order, the closing sentence of the bottom line, and the corrected masses of REST and KH."""
        t = text("r552_survivorship_corrected_economy", which)
        if "(i) ARCHIVE SIZE ORDER" not in t:
            return None
        sec = t.split("(i) ARCHIVE SIZE ORDER", 1)[1].split("(ii)", 1)[0]
        obs, cor, close = re.search(D7_OBSERVED, sec, re.M), re.search(D7_CORRECTED, sec), re.search(D7_CLOSING, t)
        rows = {a: re.search(D7_ROW.format(a=a), sec, re.M) for a in ("KH", "REST")}
        if not (obs and cor and all(rows.values())):
            return None
        kh, rest = float(rows["KH"].group(2)), float(rows["REST"].group(2))
        return {"observed_order": obs.group(1), "corrected_order": cor.group(1), "label": cor.group(2),
                "closing": close.group(1) if close else None, "KH_corrected": kh, "REST_corrected": rest,
                "REST_minus_KH": round(rest - kh, 1),
                "leader_moves": [f"{a}: {m}" for a, m in re.findall(D7_LEADER, t, re.M)]}
    out["D7_r552_archive_order"] = {"baseline": order552("baseline"), "current": order552("current")}

    def c12(which):
        """C12's quantities as C12's patterns read them (the first match: the literal v2 line of r572's header) and as
        r572 computes them on the corpus read (6c and the v3 SIGNS line; the final line's form over 291), with C12's
        criterion (share > 80) on the computed share."""
        t = text("r572_coverage_v3", which)
        sh, sg, fi = re.search(D8_SHARE, t), re.search(D8_SIGNS, t), re.search(D8_FINAL, t, re.M)
        lit = values(next(c for c in CLAIMS if c["id"] == "C12"), t) if t else {}
        if not (sh and sg and lit.get("share") is not None):
            return None
        return {"literal_share": lit["share"], "literal_read_signs_pct": lit["read_signs_pct"],
                "share": float(sh.group(1)), "signs": int(sg.group(1)), "read_signs": int(sg.group(2)),
                "read_signs_pct": float(sg.group(3)), "criterion_met": float(sh.group(1)) > 80,
                "final_line_signs": int(fi.group(1)) if fi else None,
                "final_line_read_signs_pct": float(fi.group(3)) if fi else None}
    out["D8_c12_computed"] = {"baseline": c12("baseline"), "current": c12("current")}
    return out


def fingerprint() -> str:
    parts = [text_sha(BASELINE), text_sha(CURRENT), text_sha(Path(__file__)), f"harness={HARNESS}"]
    for s in sorted({c["source"] for c in CLAIMS}):
        parts += [s, text_sha(ROOT / "analysis" / f"{s}.py"), text_sha(ROOT / "analysis" / f"{s}_results.txt")]
    return hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()


def fmt(v) -> str:
    if v is None:
        return "?"
    if isinstance(v, float):
        return f"{v:.4g}"
    return str(v)


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R712 -- THE WHOLE-CORPUS SYNOPSIS, RECHECKED")
    w("=" * 78)
    w()
    w("CLAIM CEILING: re-runs and re-reading of existing statistics; no reading, value, name or affiliation.")
    w()
    sources = sorted({c["source"] for c in CLAIMS})
    prev = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    fp = fingerprint()
    if prev.get("fingerprint") == fp:
        w(f"inputs unchanged (fingerprint {fp[:16]}...): the committed rows are carried forward")
        rows, runs_meta, diag = prev["rows"], prev["runs"], prev.get("post_hoc", {})
    else:
        base_runs = run_batch([(s, "baseline", BASELINE, {}) for s in sources])
        producers = {}
        for s in sources:
            for rel in base_runs[(s, "baseline")].get("written", {}):
                producers.setdefault(rel, s)
        deps = {s: sorted({producers[r] for r in base_runs[(s, "baseline")].get("reads", [])
                           if r in producers and producers[r] != s}) for s in sources}
        foreign = {s: sorted(r for r in base_runs[(s, "baseline")].get("reads", [])
                             if r not in producers and (r.startswith("analysis/") or r.startswith("reports/")))
                   for s in sources}
        cur_runs, remaining = {}, list(sources)
        while remaining:
            ready = [s for s in remaining if all(d in cur_runs for d in deps[s])]
            if not ready:  # a dependency cycle: run the rest against committed upstream outputs
                ready = list(remaining)
            batch = []
            for s in ready:
                upstream = {}
                for d in deps[s]:
                    if d in cur_runs:
                        for rel, path in cur_runs[d].get("written", {}).items():
                            upstream[rel] = path
                batch.append((s, "current", CURRENT, upstream))
            got = run_batch(batch)
            for s in ready:
                cur_runs[s] = got[(s, "current")]
                remaining.remove(s)
        runs_meta = {s: {"baseline_error": rel_error(base_runs[(s, "baseline")].get("error"))[-600:],
                         "current_error": rel_error(cur_runs[s].get("error"))[-600:],
                         "reads_source_rounds": deps[s], "reads_other_committed_outputs": foreign[s]} for s in sources}
        diag = post_hoc({s: {"baseline_dir": base_runs[(s, "baseline")]["dir"], "current_dir": cur_runs[s]["dir"]}
                         for s in sources})
        rows = []
        for c in CLAIMS:
            committed_text = (ROOT / "analysis" / f"{c['source']}_results.txt").read_text(encoding="utf-8", errors="replace")
            b_run, c_run = base_runs[(c["source"], "baseline")], cur_runs[c["source"]]
            errs = [rel_error(e) for e in (b_run.get("error"), c_run.get("error")) if e]
            rows.append(evaluate(c, values(c, committed_text), values(c, results_text(b_run, c["source"])),
                                 values(c, results_text(c_run, c["source"])) if not c_run.get("error") else None,
                                 [e[-300:] for e in errs]))
    w("CLAIMS (committed value -> current-corpus value; status)")
    for r in rows:
        w(f"  {r['id']} {r['status']:<15} {r['claim']}")
        w(f"      source {r['source']}")
        for k in r["committed"]:
            cv, cur = r["committed"][k], (r["current"] or {}).get(k)
            w(f"      {k:<18} {fmt(cv):>12} -> {fmt(cur):<12}")
        if r["why"]:
            w(f"      why: {r['why']}")
        for k, v in r["stale_text"].items():
            w(f"      STALE_TEXT {k}: the synopsis says {v['synopsis']}, the source says {fmt(v['source'])}")
    w()
    w("RUNS (source rounds; reads of other rounds' outputs)")
    for s, m in runs_meta.items():
        extra = []
        if m["reads_source_rounds"]:
            extra.append("reads the reruns of " + ", ".join(m["reads_source_rounds"]))
        if m["reads_other_committed_outputs"]:
            extra.append("reads committed baseline-derived outputs: " + ", ".join(m["reads_other_committed_outputs"][:6]))
        if m["baseline_error"] or m["current_error"]:
            extra.append("error: " + (m["current_error"] or m["baseline_error"]).strip().splitlines()[-1][:160])
        w(f"  {s}" + (": " + "; ".join(extra) if extra else ""))
    w()
    fails = [r["id"] for r in rows if r["status"] == "FAILS"]
    unver = [r["id"] for r in rows if r["status"] in ("NOT_REPRODUCED", "RUN_FAIL")]
    moved = [r["id"] for r in rows if r["status"] == "HOLDS_MOVED"]
    stale = [r["id"] for r in rows if r["stale_text"]]
    verdict = "SYNOPSIS_REVISED" if fails else "SYNOPSIS_UNVERIFIED_IN_PART" if unver else "SYNOPSIS_HOLDS"
    w("VERDICT")
    w(f"  {verdict}" + (f": FAILS {', '.join(fails)}" if fails else "")
      + (f"; unverified {', '.join(unver)}" if unver else ""))
    w(f"  HOLDS_MOVED (the synopsis carries the new value): {', '.join(moved) or 'none'}")
    w(f"  STALE_TEXT (the synopsis misquotes its source): {', '.join(stale) or 'none'}")
    w("  rule: REVISED iff any claim FAILS; UNVERIFIED_IN_PART iff otherwise any claim is NOT_REPRODUCED or RUN_FAIL;")
    w("        HOLDS otherwise. Moved values and stale text are wording corrections, outside the verdict.")
    w()
    w("POST-HOC DIAGNOSTICS (written after the verdict was scored; they do not alter it)")
    d1 = diag.get("D1_coverage_actual_denominators", {})
    for key in ("types", "tokens"):
        c = d1.get(key)
        if c:
            w(f"  D1 coverage over the actual lexical universe, {key}: {c['read']} / {c['function']} / {c['opaque']} "
              f"of {c['total']} = READ {c['shares_pct'][0]}% / FUNCTION {c['shares_pct'][1]}% / OPAQUE {c['shares_pct'][2]}%")
    if d1:
        w("     (r572's ledger divides by its hard-coded baseline denominators, 1237 types and 3591 tokens; on the")
        w("      current corpus the damage-marked tokens leave the lexical universe, so its printed shares do not sum")
        w("      to 100. C10's criterion, READ < 10 and FUNCTION > 60, holds on the recomputed type shares.)")
    d2 = diag.get("D2_ceiling", {})
    if d2:
        w(f"  D2 ceiling: r572 claims <= {d2['ceiling_types_claimed']} reachable types against a current universe of "
          f"{d2['current_type_universe']}: {'valid' if d2['valid'] else 'NOT VALID on the current corpus (baseline-derived count over a hard-coded denominator)'}")
    d3 = diag.get("D3_r520", {})
    if d3:
        w(f"  D3 r520: the baseline rerun moves the committed null statistics (PN+comm+qty p {d3['committed_p']} -> "
          f"{d3['baseline_rerun_p']}; string-hash order); the verdict is {d3['verdict_committed']} committed, "
          f"{d3['verdict_baseline_rerun']} on the baseline rerun and {d3['verdict_current']} on the current corpus")
    d4 = diag.get("D4_r564", {})
    if d4:
        current = (f"r564's parser reads them as signs, and its verdict becomes: '{d4['current_verdict']}'"
                   if d4["current_verdict"] is not None else "and r564 does not run on it (C28's run error)")
        w(f"  D4 r564: {d4['entries_with_glyph_damage']} of the {d4['entries_on_TY2']} *309 entries on TY2 carry glyph "
          f"damage; on the current corpus the damage marks enter the transliteration, {current}. The verdict rests on "
          f"one tablet whose *309 entries are mostly damaged and cannot be rechecked by its own code.")
    d5 = diag.get("D5_lexical_universe", {})
    if d5 and d5.get("current"):
        b, c = d5["baseline"], d5["current"]
        w(f"  D5 lexical universe: baseline {b['lexical_tokens']} tokens / {b['types']} types ({b['damaged_lexical_dropped']} "
          f"damaged tokens dropped); current {c.get('lexical_tokens')} / {c.get('types')} "
          f"({c.get('damaged_lexical_dropped')} dropped: the glyph-only damage R710 writes into the transliteration)")
    d6 = diag.get("D6_residue_own_core", {})
    if d6 and d6.get("baseline") and d6.get("current"):
        b, c = d6["baseline"], d6["current"]
        w(f"  D6 open-and-opaque residue on each corpus's own core (r572's recipe, core - oo_moved over everything "
          f"written): baseline {b['core_tokens']} - {b['oo_moved']} = {b['residue']} of {b['everything_written']} "
          f"({b['residue_pct']}%); current {c['core_tokens']} - {c['oo_moved']} = {c['residue']} of "
          f"{c['everything_written']} ({c['residue_pct']}%): C13's criterion (residue_pct < 5) is "
          f"{'met' if c['criterion_met'] else 'NOT met'} on the corpus's own count "
          f"(r572 prints {c['printed_residue']}, {c['printed_pct']}%, from the baseline's core of 228, hard-coded)")
    d7 = diag.get("D7_r552_archive_order", {})
    if d7 and d7.get("baseline") and d7.get("current"):
        b, c = d7["baseline"], d7["current"]
        w(f"  D7 r552's archive-size order under its survivorship correction: baseline {b['corrected_order']} "
          f"[{b['label']}], REST - KH {b['REST_minus_KH']:+.1f}; current {c['corrected_order']} [{c['label']}], "
          f"REST - KH {c['REST_minus_KH']:+.1f}; leading commodity moves: baseline {b['leader_moves'] or 'none'}, "
          f"current {c['leader_moves'] or 'none'} (no claim carries them; C26 reads only the commodity ladder)")
    d8 = diag.get("D8_c12_computed", {})
    if d8 and d8.get("baseline") and d8.get("current"):
        b, c = d8["baseline"], d8["current"]
        w(f"  D8 C12 as r572 computes it: READ signs carry {b['share']}% of sign occurrences and {b['read_signs']} "
          f"of {b['signs']} signs are READ ({b['read_signs_pct']}%) on the baseline; {c['share']}% and "
          f"{c['read_signs']} of {c['signs']} ({c['read_signs_pct']}%) on the current corpus. C12's patterns match "
          f"first the literal v2 line of r572's header ({c['literal_share']}% / {c['literal_read_signs_pct']}%). "
          f"C12's criterion (share > 80) on the computed share: {'met' if b['criterion_met'] else 'NOT met'} on the "
          f"baseline, {'met' if c['criterion_met'] else 'NOT met'} on the current corpus (post hoc; C12's status "
          f"reads the literal). r572's final line prints a literal 291 for the number of signs and divides by it "
          f"({c['final_line_read_signs_pct']}% READ on the current corpus, where r572 counts {c['signs']} signs)")
    w()
    if NULL_CONTROLS.exists():
        w("NULL CLAIMS AND POSITIVE CONTROLS (R688's rule; read, not rerun): " + NULL_CONTROLS.relative_to(ROOT).as_posix())
        lines = NULL_CONTROLS.read_text(encoding="utf-8").strip().split("\n")[1:]
        for line in lines:
            f = line.split("\t")
            w(f"  {f[2]:<15} {f[0]}")
        w()
    hashes = {"baseline": sha256(BASELINE), "current": sha256(CURRENT)}
    w("INPUT HASHES")
    for k, v in hashes.items():
        w(f"  {k}: {v}")
    w()
    w("Outputs:")
    for p in (OUT_JSON, OUT_TSV):
        w(f"  {p.relative_to(ROOT).as_posix()}")
    with OUT_TSV.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("id\tstatus\tsource\tclaim\tcommitted\tcurrent\tstale_text\n")
        for r in rows:
            fh.write(f"{r['id']}\t{r['status']}\t{r['source']}\t{r['claim']}\t"
                     f"{json.dumps(r['committed'], ensure_ascii=False)}\t{json.dumps(r['current'], ensure_ascii=False)}\t"
                     f"{json.dumps(r['stale_text'], ensure_ascii=False)}\n")
    result = {"round": "r712", "fingerprint": fp, "claims": len(CLAIMS), "sources": sources, "rows": rows,
              "runs": runs_meta, "fails": fails, "unverified": unver, "moved": moved, "stale_text": stale,
              "verdict": verdict, "post_hoc": diag, "input_hashes": hashes}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 1 and sys.argv[1] == "--sandbox":
        _sandbox_cli(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else None)
    else:
        main()
