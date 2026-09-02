#!/usr/bin/env python3
r"""
R688 -- STATISTICAL POWER AUDIT OF THE NEGATIVE READING BATTERIES
=================================================================
Stdlib-only Python 3.14 (json, math, random, re, hashlib, importlib,
collections).  NO numpy / scipy.  Deterministic (fixed seeds).  No network.
Do NOT commit (the user commits).  Read-only on every existing file.

WHY
---
The programme's headline reading negatives -- R508 (Linear-B value-transfer
readings, "0/26"), R518 (libation theonym readings, "0/25"), R519 (chancery
operator etymologies, "0/18") -- and the R625/R627/R628 affix / paradigm /
formula-gap gates were never run against a POSITIVE CONTROL, and a prior audit
found structural dead zones: candidates of certain lengths or categories cannot
pass the gates no matter what.  A negative returned by an instrument that could
not have returned a positive is not evidence of absence; the item is UNTESTED.
This round makes that precise, reproducible and machine-readable.

PRE-REGISTERED QUESTIONS (fixed before the script was run)
----------------------------------------------------------
Q1  GATE-PASSABILITY CENSUS.  For every candidate in R508 / R518 / R519: could
    a TRUE reading of that candidate have passed the battery's own gate stack?
    Fixed classes, applied in this priority order:
      NO_COMPARAND         untested by construction (no comparand proposed, or
                           the token is not readable)
      UNPASSABLE_CATEGORY  (R519 only, first) a fabricated control skeleton
      MATCH_BUT_GATED      strict-matched but rejected by a non-match gate
                           (the deciding gate is named)
      UNPASSABLE_LENGTH    n below the gate minimum, or the battery's own
                           pooled strict null at that length >= its 0.05 gate
      UNPASSABLE_CATEGORY  a candidate-INTRINSIC gate fails independently of
                           any match (proper_name, secure_signs, the token-
                           keyed external_non_circular gate of R518)
      SUBSTANTIVE_FAIL     testable; genuinely no strict match
      PASS                 strict match and every gate satisfied
    Corrected headline per battery: "0 of N substantively testable (M
    untestable by construction, K matched-but-gated)".  A secondary, stricter
    count reports how many of the testable items had a comparand of the SAME
    syllable count as the token (the whole-word matchers cannot return True
    for a length-mismatched pair, so such a test was decided before it ran).
Q2  POWER BY LENGTH.  For the R508 and R518 gate stacks, P(pass | TRUE reading
    of n syllables), n = 2..6, where a true reading is a random LA-shaped word
    drawn from the battery's own sign bag whose comparand is, by construction,
    its own reading (an exact strict match).  The category / secure-sign /
    external-non-circular gates are TREATED AS SATISFIED (a true proper-name
    reading in secure signs, externally attested); only the length, per-
    comparand null, pooled null and look-elsewhere gates are evaluated.  500
    simulated truths per length, using the batteries' own Monte-Carlo nulls.
    The per-comparand null is drawn at 2,000 draws per simulated truth instead
    of the batteries' 40,000 (runtime), and its closed form -- the product of
    per-position bag fractions, which is exactly what that Monte-Carlo
    estimates -- is reported beside it.  The look-elsewhere gate is evaluated
    both AS IMPLEMENTED and under the R421 definition it reproduces (expected
    chance-hit COUNT < 1), because the two differ (Section A.3).
Q3  POSITIVE CONTROLS.  The registered toponym anchors PA-I-TO, SE-TO-I-JA,
    SU-KI-RI-TA (exact LB homographs; FINDINGS.md / STATE.md) are pushed
    through R508's full stack EXACTLY as R508 processes its candidates.  Which
    gate, if any, rejects each?  The fourth registered anchor U-MI-NA-SI
    (Amnisos; STATE.md: NOT an exact LB homograph) is pushed through as a
    SUPPLEMENTARY control that exercises the sound-correspondence gate; it does
    not enter the verdict rule.  All four are additionally pushed through
    R518's eight-gate stack (supplementary) because that stack adds a self-
    match rule.
Q4  R519.  The KU-RO ~ ku-lu (*kullu) strict-match-but-length-gated fact from
    the script's own matcher, and the power of its n>=3 gate (0 at n=2 by
    construction).
Q5  R627.  For each of the 100 affix tests: the minimum achievable p under a
    PERFECT held-out signal (every held-out trial a success) given the matched
    null pools and the 50,000-permutation resolution -- the null's reach is
    evaluated under the same counterfactual, i.e. the affix's own failing
    trials count as successes inside their matched pools; the minimum
    achievable BH q over the 100-test family; and how many affixes could have
    passed q<0.05 at all -- alone (the other 99 tests as observed) and in the
    most favourable joint scenario (every affix perfect at once).
Q6  R628.  The vacuous-denominator fact (0 recurring candidate types tested),
    with the count of candidate words that fell below the >=2-artifact
    eligibility threshold.
VERDICT RULE (mechanical, printed at the end):
    NEGATIVE_BATTERIES_UNDERPOWERED_RELABEL_AS_UNTESTED if
      (C1) the substantively-testable fraction is < 0.5 in at least two of the
           three reading batteries, OR
      (C2) any of the three task-specified accepted anchors fails R508's
           as-implemented gate stack (the label under the four-anchor reading,
           with U-MI-NA-SI included, is printed for information), OR
      (C3) P(pass | true, n=2) = 0 for both R508 and R519;
    NEGATIVE_BATTERIES_ADEQUATELY_POWERED if none of C1-C3 holds and the
      minimum power over n = 3..6 is >= 0.8 for R508, R518 and R519;
    MIXED otherwise.

CLAIM CEILING (absolute)
------------------------
This round changes NO reading, value, gloss or affiliation.  It re-labels the
EVIDENTIARY STATUS of negative results: "rejected by the battery" is split into
"tested and failed" versus "untestable by construction".  Reporting that KU-RO
strict-matches ku-lu is a fact about the matcher; concluding that KU-RO IS
*kullu is NOT made here -- a strict match at n=2 has a null match rate of ~5%
under the battery's own full comparand lexicon and REMAINS UNADJUDICATED.  The
~16% substrate-affiliation posterior is untouched.  Nothing is promoted.

METHOD REUSE
------------
R508, R518, R519, R627 and R628 are imported as modules: their main() bodies
are guarded by __name__ == "__main__", and their module level performs no
heavy work and writes no files (checked); its only side effect is reseeding
the global RNG, which R688 always overrides.  The census, the positive
controls and the power simulation call each battery's OWN parser, sign
tables, matchers, sign distribution and Monte-Carlo null (R508.pooled_null /
per_comparand_null, R518.pooled_null_aug / per_comparand_null,
R519.null_match_rate).
Replication of the committed discipline numbers: R508 and R518 each call
random.seed(508 / 518) at module level and THEN import r421, whose module
level calls random.seed(421); the RNG state their main() actually consumed is
therefore seed 421, and re-running their pooled nulls from seed 421 in their
call order reproduces the committed tables bit-exactly (seed 508 / 518 does
not).  R519's full-lexicon, class and family nulls are replicated the same
way from its seed 519.  R421's "secure-sign" bag keys on SECURE_VALUES, which
overlaps UNCERTAIN_VALUES for QA/QE/QI/WA/WI/ZA/ZE/ZO, so simulated truths may
contain those eight signs (the secure_signs gate is treated as satisfied for
simulated truths anyway).
Three small pieces of main()-local logic are COPIED rather than imported and
are marked as such in the code: the per-length opaque-token count (R508/R518
main), R627's matched-null pool construction (local to matched_null) and
R628's candidate-occurrence loop (local to main).

OUTPUT
------
    analysis/r688_reading_battery_power_audit_results.txt   (the exact stdout)
    reports/r688/gate_passability_census.tsv
    reports/r688/power_by_length.tsv
    reports/r688/positive_controls.tsv
    reports/r688/power_audit.json
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Callable

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[1]
OUT_TXT = ROOT / "analysis" / "r688_reading_battery_power_audit_results.txt"
OUT_DIR = ROOT / "reports" / "r688"
OUT_CENSUS = OUT_DIR / "gate_passability_census.tsv"
OUT_POWER = OUT_DIR / "power_by_length.tsv"
OUT_CONTROLS = OUT_DIR / "positive_controls.tsv"
OUT_JSON = OUT_DIR / "power_audit.json"

SEED = 688
N_TRUTHS = 500                # simulated true readings per length
LENGTHS = (2, 3, 4, 5, 6)
N_POOL_DRAWS = 40_000         # the batteries' own N_NULL
N_PC_DRAWS_REAL = 40_000      # per-comparand null for real candidates / anchors
N_PC_DRAWS_SIM = 2_000        # per-comparand null per simulated truth (reduced)

BATTERY_SCRIPTS = {
    "r508": "analysis/r508_linb_transfer_reading_tests.py",
    "r518": "analysis/r518_libation_theonym_tests.py",
    "r519": "analysis/r519_operator_etymology_tests.py",
    "r625": "analysis/r625_suffix_paradigm_network.py",
    "r627": "analysis/r627_heldout_affix_productivity.py",
    "r628": "analysis/r628_formula_gap_induction.py",
}
EXTRA_INPUTS = {
    "r421 (imported by r508/r518)": "analysis/r421_linb_value_transfer_audit.py",
}
RESULTS_FILES = {
    "r508": "analysis/r508_linb_transfer_reading_tests_results.txt",
    "r518": "analysis/r518_libation_theonym_tests_results.txt",
    "r519": "analysis/r519_operator_etymology_tests_results.txt",
    "r627": "reports/r627/heldout_affix_productivity.json",
    "r628": "reports/r628/formula_gap_induction.json",
}
CORPUS_FILE = "data/lineara.xyz/inscriptions.json"
CORPUS_TWIN = "data/lineara.xyz/LinearAInscriptions.json"

CLASSES = (
    "NO_COMPARAND", "UNPASSABLE_LENGTH", "UNPASSABLE_CATEGORY",
    "MATCH_BUT_GATED", "SUBSTANTIVE_FAIL", "PASS",
)
UNTESTABLE = frozenset({"NO_COMPARAND", "UNPASSABLE_LENGTH", "UNPASSABLE_CATEGORY"})
TESTABLE = frozenset({"SUBSTANTIVE_FAIL", "PASS"})
VERDICT_LABELS = (
    "NEGATIVE_BATTERIES_UNDERPOWERED_RELABEL_AS_UNTESTED",
    "NEGATIVE_BATTERIES_ADEQUATELY_POWERED",
    "MIXED",
)
DENOMINATORS = {"r508": 26, "r518": 25, "r519": 18}

# (LA token, comparand skeleton, task-specified?, note)
POSITIVE_CONTROLS = [
    ("PA-I-TO", "pa-i-to", True,
     "Phaistos; LB pa-i-to; FINDINGS.md corpus-internal-secure anchor"),
    ("SE-TO-I-JA", "se-to-i-ja", True,
     "Setoia; LB se-to-i-ja; FINDINGS.md registered anchor (cult ethnikon)"),
    ("SU-KI-RI-TA", "su-ki-ri-ta", True,
     "Sybrita; LB su-ki-ri-ta; FINDINGS.md corpus-internal-secure anchor"),
    ("U-MI-NA-SI", "a-mi-ni-so", False,
     "Amnisos; LB a-mi-ni-so; FINDINGS.md corpus-internal-secure anchor; "
     "STATE.md: not an exact LB homograph; SUPPLEMENTARY (not in the verdict rule)"),
]
R519_OP_CLASS = {"KU-RO": "ALL/TOTAL", "KI-RO": "LACK/OWE",
                 "PO-TO-KU-RO": "GRAND/SUM", "SA-RA2": "DISBURSE/PAY"}

_LINES: list[str] = []


def say(text: str = "") -> None:
    print(text)
    _LINES.append(text)


def wrap(text: str, width: int = 78, indent: str = "  ") -> list[str]:
    words = text.split()
    out: list[str] = []
    line = indent
    for w in words:
        if len(line) + len(w) + 1 > width and line.strip():
            out.append(line)
            line = indent + w
        else:
            line = line + (" " if line.strip() else "") + w
    if line.strip():
        out.append(line)
    return out


def para(text: str) -> None:
    for ln in wrap(text):
        say(ln)


def fmt(x: Any, nd: int = 4) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "n/a"
    return f"{x:.{nd}f}"


def yn(v: bool) -> str:
    return "Y" if v else "N"


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_module(name: str, relative: str):
    path = ROOT / relative
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def clean(obj: Any) -> Any:
    """Make a nested structure JSON-safe (NaN -> None, tuples -> lists, sets -> sorted lists)."""
    if isinstance(obj, float):
        return None if math.isnan(obj) else obj
    if isinstance(obj, dict):
        return {str(k): clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [clean(v) for v in obj]
    if isinstance(obj, (set, frozenset)):
        return sorted(clean(v) for v in obj)
    return obj


def write_tsv(path: Path, cols: list[str], rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        handle.write("\t".join(cols) + "\n")
        for row in rows:
            handle.write("\t".join(str(row.get(c, "")) for c in cols) + "\n")


# =====================================================================
# 1.  PURE HELPERS (importable without loading any battery)
# =====================================================================
def classify(*, has_comparand: bool, readable: bool, strict: bool,
             gates: dict[str, bool] | None, length_ok: bool,
             length_gates_failed: list[str], intrinsic_failures: list[str],
             is_control: bool = False,
             unreadable_reason: str = "token not readable") -> tuple[str, str, str]:
    """Assign one of CLASSES using the pre-registered priority order.
    Returns (class, deciding_gate, reason)."""
    if not readable:
        return "NO_COMPARAND", "none (untestable: unreadable token)", unreadable_reason
    if not has_comparand:
        return "NO_COMPARAND", "none (untestable: no comparand)", "no external comparand proposed (auto-NULL)"
    if is_control:
        return ("UNPASSABLE_CATEGORY", "cited_not_control",
                "fabricated control skeleton; matches are by construction, never evidence")
    if strict:
        if gates is not None and all(gates.values()):
            return "PASS", "none", "strict match; every gate satisfied"
        failed = [k for k, v in (gates or {}).items() if not v]
        return "MATCH_BUT_GATED", ";".join(failed), "strict match rejected by gate(s): " + ", ".join(failed)
    if not length_ok:
        extra = ("; also candidate-intrinsic: " + ", ".join(intrinsic_failures)) if intrinsic_failures else ""
        return ("UNPASSABLE_LENGTH", ";".join(length_gates_failed),
                "unsatisfiable at this length: " + ", ".join(length_gates_failed) + extra)
    if intrinsic_failures:
        return ("UNPASSABLE_CATEGORY", ";".join(f.split(" ")[0] for f in intrinsic_failures),
                "candidate-intrinsic gate(s) fail regardless of match: " + ", ".join(intrinsic_failures))
    return "SUBSTANTIVE_FAIL", "strict_match", "testable; no strict match"


def census_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    counts = Counter(r["class"] for r in rows)
    testable = sum(counts[c] for c in TESTABLE)
    untestable = sum(counts[c] for c in UNTESTABLE)
    gated = counts["MATCH_BUT_GATED"]
    passes = counts["PASS"]
    same_len = sum(1 for r in rows if r["class"] in TESTABLE and not r["comparand_length_mismatch"])
    n = len(rows)
    headline = (f"{passes} of {testable} substantively testable "
                f"({untestable} untestable by construction, {gated} matched-but-gated)")
    return {
        "denominator": n,
        "classes": {c: counts.get(c, 0) for c in CLASSES},
        "substantively_testable": testable,
        "untestable_by_construction": untestable,
        "matched_but_gated": gated,
        "passes": passes,
        "testable_fraction": testable / n if n else float("nan"),
        "testable_with_same_length_comparand": same_len,
        "headline": headline,
    }


def verdict_label(testable_fraction: dict[str, float], anchor_failed: bool,
                  power_n2: dict[str, float],
                  min_power_3_to_6: dict[str, float]) -> tuple[str, dict[str, bool]]:
    c1 = sum(1 for f in testable_fraction.values() if f < 0.5) >= 2
    c2 = bool(anchor_failed)
    c3 = power_n2.get("r508", 1.0) == 0.0 and power_n2.get("r519", 1.0) == 0.0
    if c1 or c2 or c3:
        label = VERDICT_LABELS[0]
    elif all(v >= 0.8 for v in min_power_3_to_6.values()):
        label = VERDICT_LABELS[1]
    else:
        label = VERDICT_LABELS[2]
    return label, {"C1_testable_fraction_below_half_in_two_batteries": c1,
                   "C2_any_task_specified_anchor_fails_r508_stack": c2,
                   "C3_power_zero_at_n2_for_r508_and_r519": c3}


def bh_adjust(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    q = [1.0] * m
    running = 1.0
    for reverse_rank, idx in enumerate(reversed(order), 1):
        rank = m - reverse_rank + 1
        running = min(running, pvals[idx] * m / rank)
        q[idx] = min(1.0, running)
    return q


def exact_per_comparand_null(bag_counter: Counter, total: int, sb: tuple,
                             syl_ok: Callable, syllabify: Callable,
                             read_signs: Callable) -> float:
    """Closed form of a battery's per-comparand null: positions are drawn
    independently from the sign bag, so P(match) = product over positions of
    the bag fraction whose single-sign syllable satisfies the matcher."""
    if not sb:
        return float("nan")
    p = 1.0
    for syl_b in sb:
        hit = 0
        for sign, cnt in bag_counter.items():
            sa = syllabify(read_signs([sign]))
            if sa and len(sa) == 1 and syl_ok(sa, (syl_b,)):
                hit += cnt
        p *= hit / total
    return p


def opaque_len_counts(freq: Counter, token_signs_status: Callable) -> Counter:
    """COPIED from R508/R518 main(): distinct fully-readable multi-sign tokens
    per length (the look-elsewhere base)."""
    lc: Counter = Counter()
    for tok in freq:
        signs = tok.split("-")
        if len(signs) < 2:
            continue
        if token_signs_status(signs) == "PARTIAL":
            continue
        lc[len(signs)] += 1
    return lc


def parse_null_table(text: str) -> dict[int, dict[str, float]]:
    """Parse the 'n_syl  #opaque tokens  P_null(LOOSE)  P_null(STRICT)  E[...]'
    table of an R508/R518 results file."""
    out: dict[int, dict[str, float]] = {}
    pat = re.compile(r"^\s+(\d+)\s+(\d+)\s+(\d\.\d{4})\s+(\d\.\d{4})\s+(\d\.\d{3})\s*$")
    for ln in text.splitlines():
        m = pat.match(ln)
        if m:
            out[int(m.group(1))] = {"tokens": float(m.group(2)), "loose": float(m.group(3)),
                                    "strict": float(m.group(4)), "le": float(m.group(5))}
    return out


def parse_r519_tables(text: str) -> dict[str, Any]:
    """Parse the full-lexicon, class and family null tables of the R519 results file."""
    full: dict[int, dict[str, float]] = {}
    cls: dict[tuple[str, int], dict[str, float]] = {}
    fam: dict[str, float] = {}
    pat_full = re.compile(r"^\s+(\d)\s+(\d\.\d{4})\s+(\d\.\d{4})\s*$")
    pat_cls = re.compile(r"^\s+(ALL/TOTAL|LACK/OWE|DISBURSE/PAY|GRAND/SUM)\s+(\d)\s+(\d+)\s+(\d\.\d{4})\s+(\d\.\d{4})\s*$")
    pat_fam = re.compile(r"matches ANY cited etymon of (\S+)\): (\d\.\d{3})")
    for ln in text.splitlines():
        m = pat_full.match(ln)
        if m and int(m.group(1)) not in full:
            full[int(m.group(1))] = {"loose": float(m.group(2)), "strict": float(m.group(3))}
            continue
        m = pat_cls.match(ln)
        if m:
            cls[(m.group(1), int(m.group(2)))] = {"loose": float(m.group(4)), "strict": float(m.group(5))}
            continue
        m = pat_fam.search(ln)
        if m:
            fam[m.group(1)] = float(m.group(2))
    return {"full": full, "class": cls, "family": fam}


# =====================================================================
# 2.  R508 / R518 SHARED EVALUATION (mirrors each battery's main() loop)
# =====================================================================
class TransferContext:
    """Corpus + sign bag + nulls for one R421-based battery (R508 or R518)."""

    def __init__(self, label: str, mod, pooled_fn: Callable, used_lengths: set[int],
                 max_len: int, replication_seed: int):
        self.label = label
        self.mod = mod
        self.r421 = mod.r421
        self.replication_seed = replication_seed
        self.corpus = self.r421.load_corpus()
        self.freq, self.sites, _ = self.r421.extract_tokens(self.corpus)
        self.bag = mod.build_sign_distribution(self.freq)
        self.bag_counter = Counter(self.bag)
        self.len_counts = opaque_len_counts(self.freq, mod.token_signs_status)
        self.pooled_fn = pooled_fn
        # --- replication of the battery's pooled nulls: the RNG state its
        #     main() actually consumed (seed 421, set by the r421 import that
        #     follows the battery's own random.seed at module level), its
        #     lengths, its call order (loose then strict per length) ---
        random.seed(replication_seed)
        self.pooled_loose: dict[int, float] = {}
        self.pooled_strict: dict[int, float] = {}
        self.replicated_lengths: list[int] = []
        for n in sorted(used_lengths):
            if 1 <= n <= max_len:
                self.pooled_loose[n] = pooled_fn(self.bag, n, False, mod.N_NULL)
                self.pooled_strict[n] = pooled_fn(self.bag, n, True, mod.N_NULL)
                self.replicated_lengths.append(n)
        # --- extra lengths needed by the power curve (fresh seed) ---
        random.seed(SEED)
        for n in LENGTHS:
            if n not in self.pooled_strict:
                self.pooled_strict[n] = pooled_fn(self.bag, n, True, N_POOL_DRAWS)
                self.pooled_loose[n] = pooled_fn(self.bag, n, False, N_POOL_DRAWS)

    def look_elsewhere(self, n: int) -> tuple[float, float]:
        """(gate quantity as implemented = P(>=1 chance strict hit),
            R421 definition = expected count of chance strict hits)."""
        pool = self.pooled_strict.get(n, float("nan"))
        if math.isnan(pool):
            return float("nan"), float("nan")
        n_tok = self.len_counts.get(n, 0)
        le = self.mod.binom_p_at_least_one(pool, n_tok)      # as implemented
        expected = n_tok * pool                               # R421 definition
        return le, expected

    def evaluate(self, tok: str, comp_cv: str, cat: str, n_pc_draws: int,
                 circular_token_list: set | None = None) -> dict[str, Any]:
        """Process (token, comparand) exactly as the battery's main() does.
        circular_token_list=None -> R508's 7-gate stack; a set -> R518's 8-gate stack."""
        mod, r421 = self.mod, self.r421
        norm = r421.normalize_token(tok)
        signs = mod.split_signs(norm)
        rec: dict[str, Any] = {"tok": tok, "comparand": comp_cv, "cat": cat}
        if signs is None:
            rec.update({"readable": False, "n": 0, "reading": "?", "status": "UNREADABLE(*)",
                        "uncertain_signs": [], "freq": 0, "sites": [], "loose": False,
                        "strict": False})
            if hasattr(mod, "_scan_raw"):
                f, s = mod._scan_raw(self.corpus, tok)
                rec["freq"], rec["sites"] = f, s
            return rec
        key = "-".join(signs)
        n = len(signs)
        reading = mod.read_token(signs)
        uncertain_signs = [s for s in signs
                           if s in mod.UNCERTAIN_VALUES and s not in mod.STRICT_SECURE]
        rec.update({
            "readable": True, "n": n, "reading": reading,
            "status": mod.token_signs_status(signs),
            "uncertain_signs": uncertain_signs,
            "freq": self.freq.get(key, 0), "sites": sorted(self.sites.get(key, [])),
        })
        if not comp_cv:
            rec.update({"loose": False, "strict": False})
            return rec
        sb = mod.syllabify(comp_cv)
        loose_hit = mod.skeleton_match(reading, comp_cv)
        strict_hit = mod.strict_match(reading, comp_cv)
        pc_strict = mod.per_comparand_null(self.bag, comp_cv, True, n_pc_draws)
        pc_exact = exact_per_comparand_null(self.bag_counter, len(self.bag), sb,
                                            r421._syl_strict_ok, mod.syllabify, mod.read_token)
        pool_strict = self.pooled_strict.get(n, float("nan"))
        le, expected = self.look_elsewhere(n)
        gates: dict[str, bool] = {"strict_match": strict_hit}
        circular = False
        self_match = False
        if circular_token_list is not None:
            self_match = comp_cv == reading
            circular = self_match or (tok in circular_token_list)
            gates["external_non_circular"] = not circular
        gates.update({
            "proper_name": cat == "NAME",
            "secure_signs": not uncertain_signs,
            "length>=3": n >= 3,
            "pc_strict_null<0.01": (not math.isnan(pc_strict)) and pc_strict < 0.01,
            "pool_strict_null<0.05": (not math.isnan(pool_strict)) and pool_strict < 0.05,
            "E[chance]<1": (not math.isnan(le)) and le < 1.0,
        })
        gates_r421 = dict(gates)
        gates_r421["E[chance]<1"] = (not math.isnan(expected)) and expected < 1.0
        rec.update({
            "loose": loose_hit, "strict": strict_hit, "comparand_n": len(sb),
            "comparand_length_mismatch": len(sb) != n,
            "pc_strict_mc": pc_strict, "pc_strict_exact": pc_exact,
            "pool_strict": pool_strict, "p_ge1_as_implemented": le,
            "expected_chance_r421": expected,
            "self_match": self_match, "circular": circular,
            "gates": gates, "gates_r421_expectation": gates_r421,
            "verdict_as_implemented": "SUPPORTED (SPECULATIVE)" if all(gates.values()) else "NULL",
            "verdict_r421_expectation": "SUPPORTED (SPECULATIVE)" if all(gates_r421.values()) else "NULL",
        })
        return rec

    def simulate_power(self, extra_assumed: list[str]) -> list[dict[str, Any]]:
        mod, r421 = self.mod, self.r421
        rows = []
        for n in LENGTHS:
            random.seed(SEED * 100 + n)
            truths = [mod.read_token([random.choice(self.bag) for _ in range(n)])
                      for _ in range(N_TRUTHS)]
            pool = self.pooled_strict[n]
            le, expected = self.look_elsewhere(n)
            fails: Counter = Counter()
            pass_impl = pass_r421 = pc_mc_ok = pc_ex_ok = strict_ok = 0
            for reading in truths:
                strict = mod.strict_match(reading, reading)
                sb = mod.syllabify(reading)
                pc_mc = mod.per_comparand_null(self.bag, reading, True, N_PC_DRAWS_SIM)
                pc_ex = exact_per_comparand_null(self.bag_counter, len(self.bag), sb,
                                                 r421._syl_strict_ok, mod.syllabify,
                                                 mod.read_token)
                g = {
                    "strict_match": strict,
                    "length>=3": n >= 3,
                    "pc_strict_null<0.01": pc_mc < 0.01,
                    "pool_strict_null<0.05": pool < 0.05,
                    "E[chance]<1 (as implemented: P(>=1)<1)": le < 1.0,
                }
                g_exp = expected < 1.0
                for k, v in g.items():
                    if not v:
                        fails[k] += 1
                if not g_exp:
                    fails["E[chance]<1 (R421: expected count<1)"] += 1
                pass_impl += int(all(g.values()))
                pass_r421 += int(all(list(g.values())[:4]) and g_exp)
                pc_mc_ok += int(pc_mc < 0.01)
                pc_ex_ok += int(pc_ex < 0.01)
                strict_ok += int(strict)
            binding = sorted(k for k, c in fails.items() if c == N_TRUTHS)
            rows.append({
                "battery": self.label, "n_syl": n, "n_truths": N_TRUTHS,
                "p_pass_as_implemented": pass_impl / N_TRUTHS,
                "p_pass_r421_expectation_gate": pass_r421 / N_TRUTHS,
                "p_strict_self_match": strict_ok / N_TRUTHS,
                "p_pc_strict_lt_0_01_mc": pc_mc_ok / N_TRUTHS,
                "p_pc_strict_lt_0_01_exact": pc_ex_ok / N_TRUTHS,
                "pooled_strict_null": pool,
                "opaque_tokens_at_length": self.len_counts.get(n, 0),
                "p_ge1_chance_as_implemented": le,
                "expected_chance_hits_r421": expected,
                "p_family_null_lt_0_05": float("nan"),
                "p_family_null_lt_0_05_exact": float("nan"),
                "gates_assumed_satisfied": ";".join(extra_assumed),
                "binding_gates": ";".join(binding) if binding else "none",
            })
        return rows


def print_null_replication(ctx: TransferContext, file_table: dict[int, dict[str, float]]) -> dict[str, Any]:
    say(f"  replication seed = {ctx.replication_seed} (the r421 import reseeds the RNG after the "
        f"battery's own random.seed at module level); lengths {ctx.replicated_lengths} in the "
        f"battery's call order")
    say(f"  {'n_syl':>5s} {'#opaque':>8s} {'strict(rerun)':>14s} {'strict(file)':>13s} "
        f"{'loose(rerun)':>13s} {'loose(file)':>12s} {'replicated':>10s} "
        f"{'P(>=1) as impl.':>16s} {'E[count] R421':>14s}")
    repl: dict[str, Any] = {}
    for n in sorted(ctx.pooled_strict):
        le, expected = ctx.look_elsewhere(n)
        fs = file_table.get(n, {}).get("strict")
        fl = file_table.get(n, {}).get("loose")
        rep = (fs is not None and fl is not None and n in ctx.replicated_lengths
               and round(ctx.pooled_strict[n], 4) == fs and round(ctx.pooled_loose[n], 4) == fl)
        repl[str(n)] = {"strict_rerun": ctx.pooled_strict[n], "strict_file": fs,
                        "loose_rerun": ctx.pooled_loose[n], "loose_file": fl,
                        "replicated": rep, "in_battery": n in ctx.replicated_lengths,
                        "opaque_tokens": ctx.len_counts.get(n, 0),
                        "p_ge1_as_implemented": le, "expected_count_r421": expected}
        flag = "yes" if rep else ("n/a" if fs is None else "NO")
        say(f"  {n:>5d} {ctx.len_counts.get(n, 0):>8d} {ctx.pooled_strict[n]:>14.4f} "
            f"{fmt(fs):>13s} {ctx.pooled_loose[n]:>13.4f} {fmt(fl):>12s} {flag:>10s} "
            f"{le:>16.7f} {expected:>14.3f}")
    n_rep = sum(1 for v in repl.values() if v["replicated"])
    n_file = sum(1 for v in repl.values() if v["strict_file"] is not None)
    say(f"  bit-exact replication of the committed table: {n_rep}/{n_file} lengths"
        + ("" if n_rep == n_file else "  ***MISMATCH***"))
    return repl


def print_power_table(rows: list[dict[str, Any]]) -> None:
    say(f"  {'n':>2s} {'P(pass) impl.':>14s} {'P(pass) R421-E':>15s} {'P(self-strict)':>14s} "
        f"{'P(pc<.01) MC':>13s} {'P(pc<.01) exact':>16s} {'pool_strict':>11s} {'E[count]':>9s} binding gates")
    for row in rows:
        say(f"  {row['n_syl']:>2d} {row['p_pass_as_implemented']:>14.3f} "
            f"{row['p_pass_r421_expectation_gate']:>15.3f} {row['p_strict_self_match']:>14.3f} "
            f"{row['p_pc_strict_lt_0_01_mc']:>13.3f} "
            f"{row['p_pc_strict_lt_0_01_exact']:>16.3f} {row['pooled_strict_null']:>11.4f} "
            f"{row['expected_chance_hits_r421']:>9.3f} {row['binding_gates']}")


def control_row(rec: dict[str, Any], tok: str, comp: str, task_spec: bool, note: str,
                stack: str) -> dict[str, Any]:
    g = rec["gates"]
    gr = rec["gates_r421_expectation"]
    rejecting = [k for k, v in g.items() if not v]
    rejecting_r421 = [k for k, v in gr.items() if not v]
    return {
        "stack": stack, "anchor": tok, "comparand": comp, "task_specified": task_spec,
        "in_corpus": rec["freq"] > 0, "freq": rec["freq"], "sites": ";".join(rec["sites"]),
        "n_syl": rec["n"], "sign_status": rec["status"], "reading": rec["reading"],
        "loose_match": rec["loose"], "strict_match": rec["strict"],
        "pc_strict_null_mc": rec["pc_strict_mc"], "pc_strict_null_exact": rec["pc_strict_exact"],
        "pooled_strict_null": rec["pool_strict"],
        "p_ge1_chance_as_implemented": rec["p_ge1_as_implemented"],
        "expected_chance_hits_r421": rec["expected_chance_r421"],
        "gates": dict(g),
        "verdict_as_implemented": rec["verdict_as_implemented"],
        "rejecting_gates_as_implemented": ";".join(rejecting) if rejecting else "none",
        "verdict_r421_expectation_gate": rec["verdict_r421_expectation"],
        "rejecting_gates_r421_expectation": ";".join(rejecting_r421) if rejecting_r421 else "none",
        "note": note,
    }


def say_control(row: dict[str, Any]) -> None:
    rej = row["rejecting_gates_as_implemented"]
    rej421 = row["rejecting_gates_r421_expectation"]
    say(f"  {row['anchor']:<12s} /{row['reading']}/ ~ /{row['comparand']}/  f={row['freq']} "
        f"sites={len(row['sites'].split(';')) if row['sites'] else 0} n={row['n_syl']} "
        f"signs={row['sign_status']}  match="
        f"{'STRICT' if row['strict_match'] else ('LOOSE-only' if row['loose_match'] else 'NONE')}")
    say("      gates: " + ", ".join(f"{k}={yn(v)}" for k, v in row["gates"].items()))
    say(f"      pc_strict(MC)={fmt(row['pc_strict_null_mc'])} pc_strict(exact)={fmt(row['pc_strict_null_exact'], 6)} "
        f"pool_strict={fmt(row['pooled_strict_null'])} P(>=1)={row['p_ge1_chance_as_implemented']:.4f} "
        f"E[count]={row['expected_chance_hits_r421']:.3f}")
    say(f"      >>> as implemented: {row['verdict_as_implemented']}"
        + (f"  (rejected by: {rej})" if rej != "none" else "")
        + f"   | with R421 expected-count gate: {row['verdict_r421_expectation_gate']}"
        + (f"  (rejected by: {rej421})" if rej421 != "none" else ""))


# =====================================================================
# 3.  MAIN
# =====================================================================
def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    BAR = "=" * 78
    SUB = "-" * 78
    summary: dict[str, Any] = {
        "round": "r688", "seed": SEED, "n_truths_per_length": N_TRUTHS,
        "lengths": list(LENGTHS), "pooled_null_draws": N_POOL_DRAWS,
        "per_comparand_draws_real": N_PC_DRAWS_REAL,
        "per_comparand_draws_simulated": N_PC_DRAWS_SIM,
        "classes": list(CLASSES), "verdict_labels": list(VERDICT_LABELS),
        "denominators": DENOMINATORS,
    }

    say(BAR)
    say("R688 -- STATISTICAL POWER AUDIT OF THE NEGATIVE READING BATTERIES")
    say(BAR)
    say("")
    para("CLAIM CEILING: this round changes no reading; it re-labels the evidentiary "
         "status of negative results.  'Rejected by the battery' is split into "
         "'tested and failed' versus 'untestable by construction'.  No value, gloss "
         "or affiliation is proposed, promoted or moved.")
    say("")
    say(f"  seed={SEED}   truths per length={N_TRUTHS}   lengths={list(LENGTHS)}")
    say(f"  pooled-null draws={N_POOL_DRAWS} (the batteries' own N_NULL)   "
        f"per-comparand draws: real={N_PC_DRAWS_REAL}, simulated={N_PC_DRAWS_SIM} (reduced for runtime)")
    say("")

    # ---- inputs ----
    say(BAR)
    say("0.  INPUTS (SHA-256)")
    say(SUB)
    hashes: dict[str, str] = {}
    for rel in list(BATTERY_SCRIPTS.values()) + [CORPUS_FILE]:
        hashes[rel] = sha256_of(ROOT / rel)
        say(f"  {hashes[rel]}  {rel}")
    extra_hashes: dict[str, str] = {}
    for label, rel in EXTRA_INPUTS.items():
        extra_hashes[rel] = sha256_of(ROOT / rel)
        say(f"  {extra_hashes[rel]}  {rel}  [{label}]")
    twin_hash = sha256_of(ROOT / CORPUS_TWIN)
    say(f"  {twin_hash}  {CORPUS_TWIN}  [byte-identical to inscriptions.json: "
        f"{twin_hash == hashes[CORPUS_FILE]}]")
    summary["inputs_sha256"] = hashes
    summary["extra_inputs_sha256"] = {**extra_hashes, CORPUS_TWIN: twin_hash}
    summary["corpus_twin_identical"] = twin_hash == hashes[CORPUS_FILE]
    say("")

    # ---- load batteries (module level is light; main() is guarded) ----
    r508 = load_module("r688_r508", BATTERY_SCRIPTS["r508"])
    r518 = load_module("r688_r518", BATTERY_SCRIPTS["r518"])
    r519 = load_module("r688_r519", BATTERY_SCRIPTS["r519"])
    census_rows: list[dict[str, Any]] = []
    power_rows: list[dict[str, Any]] = []

    # =================================================================
    # A.  R508
    # =================================================================
    say(BAR)
    say("A.  R508 -- LINEAR-B VALUE-TRANSFER READINGS  (headline '0 of 26')")
    say(SUB)
    used508: set[int] = set()
    for tok, proposed, *_ in r508.CANDIDATES:
        signs = r508.split_signs(tok)
        if signs:
            used508.add(len(signs))
        if proposed:
            sb = r508.syllabify(r508.comparand_cv(proposed))
            if sb:
                used508.add(len(sb))
    ctx508 = TransferContext("r508", r508, r508.pooled_null, used508, 8, r508.r421.SEED)
    file508 = parse_null_table((ROOT / RESULTS_FILES["r508"]).read_text(encoding="utf-8"))
    say("A.1  The battery's own pooled skeleton-match null, re-run in its seed/call order")
    repl508 = print_null_replication(ctx508, file508)
    summary["null_replication_r508"] = repl508
    say(f"  sign bag: {len(ctx508.bag)} sign tokens, {len(ctx508.bag_counter)} distinct; transfer-uncertain "
        f"signs present in the bag: "
        + ", ".join(sorted(s for s in ctx508.bag_counter if s in r508.UNCERTAIN_VALUES)))
    say("")

    # --- census ---
    random.seed(SEED)
    r508_recs: list[dict[str, Any]] = []
    for tok, proposed, gloss, cat, src in r508.CANDIDATES:
        comp = r508.comparand_cv(proposed) if proposed else ""
        rec = ctx508.evaluate(tok, comp, cat, N_PC_DRAWS_REAL)
        n = rec["n"]
        pool = ctx508.pooled_strict.get(n, float("nan"))
        length_gates = []
        if n < 3:
            length_gates.append("length>=3")
        if math.isnan(pool) or pool >= 0.05:
            length_gates.append("pool_strict_null<0.05")
        intrinsic = []
        if cat != "NAME":
            intrinsic.append(f"proper_name (cat={cat})")
        if rec["uncertain_signs"]:
            intrinsic.append(f"secure_signs (transfer-uncertain {','.join(rec['uncertain_signs'])})")
        klass, deciding, reason = classify(
            has_comparand=bool(comp), readable=rec["readable"], strict=rec["strict"],
            gates=rec.get("gates"), length_ok=not length_gates,
            length_gates_failed=length_gates, intrinsic_failures=intrinsic)
        census_rows.append({
            "battery": "r508", "candidate": tok, "hypothesis": "LB-transfer", "comparand": comp,
            "n_syl": n, "comparand_n_syl": rec.get("comparand_n", ""), "category": cat,
            "reading": rec["reading"], "strict_match": rec["strict"], "loose_match": rec["loose"],
            "class": klass, "deciding_gate": deciding, "reason": reason,
            "failed_gates": ";".join(k for k, v in rec.get("gates", {}).items() if not v),
            "comparand_length_mismatch": bool(rec.get("comparand_length_mismatch", False)),
            "pooled_strict_null": pool, "pc_strict_null_mc": rec.get("pc_strict_mc", float("nan")),
            "pc_strict_null_exact": rec.get("pc_strict_exact", float("nan")),
            "battery_verdict_rerun": rec.get("verdict_as_implemented", "NULL"),
        })
        r508_recs.append(rec)
    say("A.2  Gate-passability census (priority: NO_COMPARAND > MATCH_BUT_GATED > UNPASSABLE_LENGTH")
    say("     > UNPASSABLE_CATEGORY > SUBSTANTIVE_FAIL > PASS)")
    say(f"  {'candidate':<14s} {'comparand':<12s} {'n':>2s} {'cat':<6s} {'strict':>6s} "
        f"{'class':<20s} {'deciding gate':<34s} reason")
    for row in [r for r in census_rows if r["battery"] == "r508"]:
        say(f"  {row['candidate']:<14s} {(row['comparand'] or '-'):<12s} {row['n_syl']:>2d} "
            f"{row['category']:<6s} {yn(row['strict_match']):>6s} {row['class']:<20s} "
            f"{row['deciding_gate']:<34s} {row['reason']}")
    s508 = census_summary([r for r in census_rows if r["battery"] == "r508"])
    say("")
    say(f"  CORRECTED HEADLINE (R508): {s508['headline']}")
    say("    classes: " + ", ".join(f"{c}={s508['classes'][c]}" for c in CLASSES))
    say(f"    stricter count -- testable AND same-length comparand: "
        f"{s508['testable_with_same_length_comparand']} of {s508['substantively_testable']}")
    say("")

    # --- E-gate audit ---
    say("A.3  Look-elsewhere gate audit ('E[chance]<1')")
    le2, exp2 = ctx508.look_elsewhere(2)
    le3, exp3 = ctx508.look_elsewhere(3)
    para("R508 (and R518) label their seventh gate 'E[chance]<1' but implement it as "
         "binom_p_at_least_one(pool_strict, #opaque tokens) < 1.0, i.e. the PROBABILITY of "
         ">=1 chance strict hit, which is strictly below 1 at every length (it equals "
         f"{le2:.7f} at n=2, printed as 1.000).  R421, whose gate this reproduces, defined "
         "the quantity as the EXPECTED COUNT #tokens x P_null_strict and required it < 1.  "
         f"Under R421's definition the count is {exp2:.2f} at n=2 and {exp3:.2f} at n=3, so "
         "n=3 would ALSO be a dead zone; as implemented the gate never bites, and the "
         "two-syllable rejections are produced by 'length>=3' and 'pool_strict_null<0.05' "
         f"(pooled strict null {ctx508.pooled_strict[2]:.4f} >= 0.05) alone.  Both readings "
         "of the gate are carried through the power curves and the positive controls; the "
         "census uses the stack AS IMPLEMENTED.")
    e_audit = {
        "as_implemented": "binom_p_at_least_one(pool_strict, n_opaque) < 1.0 (a probability; never fails)",
        "r421_definition": "n_opaque * pool_strict < 1.0 (expected count)",
        "r508_p_ge1_n2": le2, "r508_expected_n2": exp2, "r508_expected_n3": exp3,
        "r508_expected_n4": ctx508.look_elsewhere(4)[1],
        "e_gate_passes_at_n2_as_implemented": le2 < 1.0,
    }
    say("")

    # --- positive controls ---
    say("A.4  Positive controls: registered anchors through R508's full gate stack")
    random.seed(SEED + 1)
    control_rows: list[dict[str, Any]] = []
    for tok, comp, task_spec, note in POSITIVE_CONTROLS:
        rec = ctx508.evaluate(tok, comp, "NAME", N_PC_DRAWS_REAL)
        row = control_row(rec, tok, comp, task_spec, note, "r508")
        control_rows.append(row)
        say_control(row)
    anchors_failed_task = [r["anchor"] for r in control_rows
                           if r["task_specified"] and r["verdict_as_implemented"] == "NULL"]
    anchors_failed_all = [r["anchor"] for r in control_rows if r["verdict_as_implemented"] == "NULL"]
    anchors_failed_r421 = [r["anchor"] for r in control_rows
                           if r["verdict_r421_expectation_gate"] == "NULL"]
    say("")
    say(f"  task-specified anchors (PA-I-TO, SE-TO-I-JA, SU-KI-RI-TA) rejected by the as-implemented "
        f"stack: {anchors_failed_task or 'none'}")
    say(f"  including the supplementary U-MI-NA-SI: {anchors_failed_all or 'none'}")
    say(f"  rejected under the R421 expected-count gate: {anchors_failed_r421 or 'none'}")
    say("")

    # --- power ---
    say("A.5  Power by length: P(pass | TRUE reading of n syllables) under R508's stack")
    para("A true reading = a random word from R508's sign bag whose comparand is its own "
         "reading (strict match by construction).  proper_name and secure_signs are TREATED AS "
         "SATISFIED.  Evaluated gates: length>=3, pc_strict_null<0.01 (battery MC at "
         f"{N_PC_DRAWS_SIM} draws, and closed form), pool_strict_null<0.05 (battery MC at "
         f"{N_POOL_DRAWS} draws), and the look-elsewhere gate in both readings.")
    rows508 = ctx508.simulate_power(["proper_name", "secure_signs"])
    power_rows.extend(rows508)
    print_power_table(rows508)
    say("")

    # =================================================================
    # B.  R518
    # =================================================================
    say(BAR)
    say("B.  R518 -- LIBATION THEONYM / LITURGICAL READINGS  (headline '0 of 25')")
    say(SUB)
    used518: set[int] = set()
    for tok, hyp, proposed, *_ in r518.CANDIDATES:
        signs = r518.split_signs(r518.normalize_token(tok))
        if signs:
            used518.add(len(signs))
        if proposed:
            sb = r518.syllabify(r518.comparand_cv(proposed))
            if sb:
                used518.add(len(sb))
    ctx518 = TransferContext("r518", r518, r518.pooled_null_aug, used518, 9, r518.r421.SEED)
    file518 = parse_null_table((ROOT / RESULTS_FILES["r518"]).read_text(encoding="utf-8"))
    say("B.1  The battery's own AUGMENTED pooled null, re-run in its seed/call order")
    repl518 = print_null_replication(ctx518, file518)
    summary["null_replication_r518"] = repl518
    say("")

    random.seed(SEED + 2)
    r518_recs: list[dict[str, Any]] = []
    for tok, hyp, proposed, gloss, cat, src, note in r518.CANDIDATES:
        comp = r518.comparand_cv(proposed) if proposed else ""
        rec = ctx518.evaluate(tok, comp, cat, N_PC_DRAWS_REAL,
                              circular_token_list=r518.PROGRAM_INTERNAL)
        n = rec["n"]
        pool = ctx518.pooled_strict.get(n, float("nan"))
        length_gates = []
        if n < 3:
            length_gates.append("length>=3")
        if math.isnan(pool) or pool >= 0.05:
            length_gates.append("pool_strict_null<0.05")
        intrinsic = []
        if rec["readable"] and comp:
            if cat != "NAME":
                intrinsic.append(f"proper_name (cat={cat})")
            if rec["uncertain_signs"]:
                intrinsic.append(f"secure_signs (transfer-uncertain {','.join(rec['uncertain_signs'])})")
            if rec["circular"] and not rec["self_match"]:
                intrinsic.append("external_non_circular (token-keyed: token on PROGRAM_INTERNAL, "
                                 "comparand external)")
        klass, deciding, reason = classify(
            has_comparand=bool(comp), readable=rec["readable"], strict=rec["strict"],
            gates=rec.get("gates"), length_ok=not length_gates,
            length_gates_failed=length_gates, intrinsic_failures=intrinsic,
            unreadable_reason="token not readable (unread logogram *301)")
        census_rows.append({
            "battery": "r518", "candidate": tok, "hypothesis": hyp, "comparand": comp,
            "n_syl": n, "comparand_n_syl": rec.get("comparand_n", ""), "category": cat,
            "reading": rec["reading"], "strict_match": rec["strict"], "loose_match": rec["loose"],
            "class": klass, "deciding_gate": deciding, "reason": reason,
            "failed_gates": ";".join(k for k, v in rec.get("gates", {}).items() if not v),
            "comparand_length_mismatch": bool(rec.get("comparand_length_mismatch", False)),
            "pooled_strict_null": pool, "pc_strict_null_mc": rec.get("pc_strict_mc", float("nan")),
            "pc_strict_null_exact": rec.get("pc_strict_exact", float("nan")),
            "battery_verdict_rerun": rec.get("verdict_as_implemented", "NULL"),
        })
        r518_recs.append(rec)
    say("B.2  Gate-passability census")
    say(f"  {'candidate':<19s} {'comparand':<13s} {'n':>2s} {'cat':<6s} {'strict':>6s} "
        f"{'class':<20s} {'deciding gate':<34s} reason")
    for row in [r for r in census_rows if r["battery"] == "r518"]:
        say(f"  {row['candidate']:<19s} {(row['comparand'] or '-'):<13s} {row['n_syl']:>2d} "
            f"{row['category']:<6s} {yn(row['strict_match']):>6s} {row['class']:<20s} "
            f"{row['deciding_gate']:<34s} {row['reason']}")
    s518 = census_summary([r for r in census_rows if r["battery"] == "r518"])
    say("")
    say(f"  CORRECTED HEADLINE (R518): {s518['headline']}")
    say("    classes: " + ", ".join(f"{c}={s518['classes'][c]}" for c in CLASSES))
    say(f"    stricter count -- testable AND same-length comparand: "
        f"{s518['testable_with_same_length_comparand']} of {s518['substantively_testable']}")
    n_token_keyed = sum(1 for r in census_rows if r["battery"] == "r518"
                        and "token-keyed" in r["reason"])
    n_self = sum(1 for r in r518_recs if r.get("self_match"))
    para(f"NOTE: {n_token_keyed} NAME-comparand hypotheses on the S3 family (JA-SA-SA-RA-ME etc.) "
         "are unpassable because R518's external_non_circular gate is keyed on the LA TOKEN "
         "(tok in PROGRAM_INTERNAL), not on the comparand: an externally attested Ugaritic / "
         f"Hurrian theonym cannot pass for these tokens under any match.  {n_self} candidates "
         "(I-DA-MA-TE, DA-MA-TE) strict-match and are rejected by the same gate as self-matches "
         "(comparand == the token's own LB reading), a rule that also rejects every exact LB "
         "homograph -- see B.4.")
    say("")

    say("B.3  Power by length under R518's 8-gate stack (external_non_circular, proper_name,")
    say("     secure_signs treated as satisfied)")
    rows518 = ctx518.simulate_power(["external_non_circular", "proper_name", "secure_signs"])
    power_rows.extend(rows518)
    print_power_table(rows518)
    say("")

    say("B.4  Supplementary: the registered anchors under R518's 8-gate stack")
    random.seed(SEED + 4)
    control_rows_518: list[dict[str, Any]] = []
    for tok, comp, task_spec, note in POSITIVE_CONTROLS:
        rec = ctx518.evaluate(tok, comp, "NAME", N_PC_DRAWS_REAL,
                              circular_token_list=r518.PROGRAM_INTERNAL)
        row = control_row(rec, tok, comp, task_spec, note, "r518")
        control_rows_518.append(row)
        say_control(row)
    anchors_failed_518 = [r["anchor"] for r in control_rows_518 if r["verdict_as_implemented"] == "NULL"]
    say("")
    say(f"  anchors rejected by R518's stack: {anchors_failed_518 or 'none'}  (informational; not in the verdict rule)")
    para("An exact LB homograph is, by construction, its own LB-transfer reading, so R518's "
         "self-match rule (comparand == reading -> circular) rejects every exact homograph "
         "including the accepted toponym anchors.  Under that stack no exact-homograph reading "
         "could ever pass.")
    say("")

    # =================================================================
    # C.  R519
    # =================================================================
    say(BAR)
    say("C.  R519 -- CHANCERY OPERATOR ETYMOLOGIES  (headline '0 of 18')")
    say(SUB)
    bag519, n_tokens519 = r519.load_sign_bag()
    bagc519 = Counter(bag519)
    FULL = [(f, g) for f, g, _c in r519.COMPARANDA]
    lengths519 = sorted({len(r519.syllabify(f)) for f, _g, _c in r519.COMPARANDA if r519.syllabify(f)})
    file519 = parse_r519_tables((ROOT / RESULTS_FILES["r519"]).read_text(encoding="utf-8"))
    # bit-exact replication: R519 seeds 519 at module level and main() consumes
    # the RNG in this order: per length (full loose, full strict, then per
    # class loose, strict); then the per-operator family nulls.
    random.seed(r519.SEED)
    full_loose: dict[int, float] = {}
    full_strict: dict[int, float] = {}
    cls_loose: dict[tuple[str, int], float] = {}
    cls_strict: dict[tuple[str, int], float] = {}
    for n in lengths519:
        full_loose[n] = r519.null_match_rate(bag519, n, FULL, False, r519.N_NULL)
        full_strict[n] = r519.null_match_rate(bag519, n, FULL, True, r519.N_NULL)
        for cls, entries in r519.COMP_BY_CLASS.items():
            cls_loose[(cls, n)] = r519.null_match_rate(bag519, n, entries, False, r519.N_NULL)
            cls_strict[(cls, n)] = r519.null_match_rate(bag519, n, entries, True, r519.N_NULL)
    fam_null: dict[str, float] = {}
    for op, hyps in r519.HYPOTHESES.items():
        n_op = len(r519.syllabify(r519.OPERATORS[op]["reading"]))
        cited = [(et, src) for et, src, _w in hyps if "uncited" not in src]
        fam_null[op] = r519.null_match_rate(bag519, n_op, cited, True, r519.N_NULL)
    say(f"C.1  R519's own nulls re-run in its seed ({r519.SEED}) and call order vs the results file")
    say(f"  sign bag: {len(bag519)} sign tokens over {n_tokens519} distinct syllabic tokens")
    rep519: dict[str, Any] = {"full": {}, "class": {}, "family": {}}
    for n in lengths519:
        fv = file519["full"].get(n, {})
        ok = (round(full_loose[n], 4) == fv.get("loose")) and (round(full_strict[n], 4) == fv.get("strict"))
        rep519["full"][str(n)] = {"loose_rerun": full_loose[n], "strict_rerun": full_strict[n],
                                  "loose_file": fv.get("loose"), "strict_file": fv.get("strict"),
                                  "replicated": ok}
        say(f"  full lexicon n={n}: loose {full_loose[n]:.4f} (file {fmt(fv.get('loose'))})  "
            f"strict {full_strict[n]:.4f} (file {fmt(fv.get('strict'))})  {'replicated' if ok else 'NO'}")
    n_cls_ok = n_cls = 0
    for (cls, n), v in cls_strict.items():
        fv = file519["class"].get((cls, n))
        if fv is None:
            continue
        n_cls += 1
        ok = round(v, 4) == fv["strict"] and round(cls_loose[(cls, n)], 4) == fv["loose"]
        n_cls_ok += int(ok)
        rep519["class"][f"{cls}|{n}"] = {"loose_rerun": cls_loose[(cls, n)], "strict_rerun": v,
                                         "loose_file": fv["loose"], "strict_file": fv["strict"],
                                         "replicated": ok}
    say(f"  class sub-lexicon nulls replicated: {n_cls_ok}/{n_cls}")
    n_fam_ok = 0
    for op, v in fam_null.items():
        fv = file519["family"].get(op)
        ok = fv is not None and round(v, 3) == fv
        n_fam_ok += int(ok)
        rep519["family"][op] = {"rerun": v, "file": fv, "replicated": ok}
    say("  per-operator family strict nulls: " + ", ".join(f"{k}={v:.4f}" for k, v in fam_null.items())
        + f"  (replicated {n_fam_ok}/{len(fam_null)})")
    summary["null_replication_r519"] = rep519
    say("")

    for op, hyps in r519.HYPOTHESES.items():
        od = r519.OPERATORS[op]
        reading = od["reading"]
        n = len(r519.syllabify(reading))
        for etymon, src, why in hyps:
            control = "uncited" in src
            loose = r519.skeleton_match(reading, etymon)
            strict = r519.strict_match(reading, etymon)
            gates = {
                "strict_match": strict,
                "cited_not_control": not control,
                "secure_signs": not od["uncertain"],
                "length>=3": n >= 3,
                "family_null<0.05": fam_null[op] < 0.05,
            }
            intrinsic = []
            if od["uncertain"]:
                intrinsic.append(f"secure_signs (transfer-uncertain {','.join(od['uncertain'])})")
            klass, deciding, reason = classify(
                has_comparand=True, readable=True, strict=strict, gates=gates,
                length_ok=n >= 3, length_gates_failed=["length>=3"] if n < 3 else [],
                intrinsic_failures=intrinsic, is_control=control)
            sb = r519.syllabify(etymon)
            pc_exact = exact_per_comparand_null(bagc519, len(bag519), sb, r519._syl_strict_ok,
                                                r519.syllabify, r519.read_signs)
            census_rows.append({
                "battery": "r519", "candidate": op, "hypothesis": src, "comparand": etymon,
                "n_syl": n, "comparand_n_syl": len(sb),
                "category": "CONTROL" if control else R519_OP_CLASS[op], "reading": reading,
                "strict_match": strict, "loose_match": loose, "class": klass,
                "deciding_gate": deciding, "reason": reason,
                "failed_gates": ";".join(k for k, v in gates.items() if not v),
                "comparand_length_mismatch": len(sb) != n,
                "pooled_strict_null": cls_strict.get((R519_OP_CLASS[op], n), float("nan")),
                "pc_strict_null_mc": float("nan"), "pc_strict_null_exact": pc_exact,
                "battery_verdict_rerun": "BEATS null" if all(gates.values()) else "NULL",
            })
    say("C.2  Gate-passability census (fabricated controls classified first as UNPASSABLE_CATEGORY)")
    say(f"  {'operator':<12s} {'etymon':<12s} {'n':>2s} {'class-null':>10s} {'strict':>6s} "
        f"{'class':<20s} {'deciding gate':<26s} reason")
    for row in [r for r in census_rows if r["battery"] == "r519"]:
        say(f"  {row['candidate']:<12s} {row['comparand']:<12s} {row['n_syl']:>2d} "
            f"{fmt(row['pooled_strict_null']):>10s} {yn(row['strict_match']):>6s} "
            f"{row['class']:<20s} {row['deciding_gate']:<26s} {row['reason']}")
    s519 = census_summary([r for r in census_rows if r["battery"] == "r519"])
    say("")
    say(f"  CORRECTED HEADLINE (R519): {s519['headline']}")
    say("    classes: " + ", ".join(f"{c}={s519['classes'][c]}" for c in CLASSES))
    say(f"    stricter count -- testable AND same-length comparand: "
        f"{s519['testable_with_same_length_comparand']} of {s519['substantively_testable']}")
    say("")

    # --- KU-RO fact ---
    kuro_strict = r519.strict_match("ku-ro", "ku-lu")
    kuro_loose = r519.skeleton_match("ku-ro", "ku-lu")
    kuro_pc = exact_per_comparand_null(bagc519, len(bag519), r519.syllabify("ku-lu"),
                                       r519._syl_strict_ok, r519.syllabify, r519.read_signs)
    kuro_row = next(r for r in census_rows if r["battery"] == "r519"
                    and r["candidate"] == "KU-RO" and r["comparand"] == "ku-lu")
    say("C.3  KU-RO ~ ku-lu (Akk. kullu) -- the script's own matcher")
    say(f"  strict_match('ku-ro','ku-lu') = {kuro_strict}   skeleton_match = {kuro_loose}")
    say(f"  gates failed: {kuro_row['failed_gates']}  -> class {kuro_row['class']}")
    say(f"  n = 2 -> gate 'length>=3' fails BY CONSTRUCTION; every other gate is satisfied "
        f"(cited, secure signs, family null {fam_null['KU-RO']:.4f} < 0.05)")
    say(f"  null context: full-lexicon strict null at n=2 = {full_strict[2]:.4f}; "
        f"ALL/TOTAL class strict null at n=2 = {cls_strict[('ALL/TOTAL', 2)]:.4f}; "
        f"P(random 2-sign LA word strict-matches ku-lu) = {kuro_pc:.4f}")
    para("STATUS: a strict match at n=2 has a null match rate of roughly 5% against the "
         "battery's own full comparand lexicon; it is neither promoted nor dismissed here and "
         "REMAINS UNADJUDICATED.  This is not a reading.")
    say("")

    # --- r519 power ---
    say("C.4  Power by length under R519's gate (cited_not_control and secure_signs treated as")
    say("     satisfied; the family null of a simulated truth is its own per-comparand null)")
    rows519 = []
    for n in LENGTHS:
        random.seed(SEED * 100 + 50 + n)
        truths = [r519.read_signs([random.choice(bag519) for _ in range(n)]) for _ in range(N_TRUTHS)]
        passed = strict_ok = fam_ok = fam_ex_ok = 0
        for reading in truths:
            strict = r519.strict_match(reading, reading)
            fam = r519.null_match_rate(bag519, n, [(reading, "simulated truth")], True, N_PC_DRAWS_SIM)
            fam_ex = exact_per_comparand_null(bagc519, len(bag519), r519.syllabify(reading),
                                              r519._syl_strict_ok, r519.syllabify, r519.read_signs)
            strict_ok += int(strict)
            fam_ok += int(fam < 0.05)
            fam_ex_ok += int(fam_ex < 0.05)
            passed += int(strict and n >= 3 and fam < 0.05)
        binding = []
        if n < 3:
            binding.append("length>=3")
        if fam_ok == 0:
            binding.append("family_null<0.05")
        row = {
            "battery": "r519", "n_syl": n, "n_truths": N_TRUTHS,
            "p_pass_as_implemented": passed / N_TRUTHS,
            "p_pass_r421_expectation_gate": float("nan"),
            "p_strict_self_match": strict_ok / N_TRUTHS,
            "p_pc_strict_lt_0_01_mc": float("nan"), "p_pc_strict_lt_0_01_exact": float("nan"),
            "pooled_strict_null": full_strict.get(n, float("nan")),
            "opaque_tokens_at_length": "", "p_ge1_chance_as_implemented": float("nan"),
            "expected_chance_hits_r421": float("nan"),
            "p_family_null_lt_0_05": fam_ok / N_TRUTHS,
            "p_family_null_lt_0_05_exact": fam_ex_ok / N_TRUTHS,
            "gates_assumed_satisfied": "cited_not_control;secure_signs",
            "binding_gates": ";".join(binding) if binding else "none",
        }
        rows519.append(row)
        say(f"  n={n}: P(pass|true) = {row['p_pass_as_implemented']:.3f}   "
            f"P(self strict) = {row['p_strict_self_match']:.3f}   "
            f"P(family null<0.05) MC = {row['p_family_null_lt_0_05']:.3f}, exact = "
            f"{row['p_family_null_lt_0_05_exact']:.3f}   binding: {row['binding_gates']}")
    power_rows.extend(rows519)
    say("")

    # =================================================================
    # D.  R627
    # =================================================================
    say(BAR)
    say("D.  R627 -- HELD-OUT AFFIX PRODUCTIVITY  (100 tests, BH q; reported passes: 0)")
    say(SUB)
    r627 = load_module("r688_r627", BATTERY_SCRIPTS["r627"])
    r625 = r627.r625
    records, diag = r625.load_records()
    occs, by_type = r627.build_type_data(records)
    committed627 = json.loads((ROOT / RESULTS_FILES["r627"]).read_text(encoding="utf-8"))
    committed_rows = {(r["orientation"], r["affix"]): r for r in committed627["rows"]}
    m_tests = int(committed627["tests"])
    say(f"  corpus: {diag['source_path']} records={diag['raw_records']} "
        f"eligible types={len(by_type)}  committed tests={m_tests} permutations={committed627['permutations']}")

    def build_pools(orientation: str):
        # COPIED from R627.matched_null (its pool construction is local to that
        # function): fold-specific unseen types keyed by (length, freq_bin).
        pools = {}
        for fold in range(5):
            train_types = {
                pieces for pieces, occs_ in by_type.items()
                if any(r627.fold_for(o.artifact) != fold for o in occs_)
            }
            bucket = defaultdict(list)
            for pieces, occs_ in by_type.items():
                if pieces in train_types:
                    continue
                if not any(r627.fold_for(o.artifact) == fold for o in occs_):
                    continue
                key = (len(pieces), r627.freq_bin(len(occs_)))
                bucket[key].append((pieces, r627.analogous(r627.stem_of(pieces, orientation),
                                                           orientation, train_types)))
            pools[fold] = bucket
        return pools

    affix_rows: list[dict[str, Any]] = []
    for orientation in ("suffix", "prefix"):
        affixes, types_by_affix = r627.inventory(by_type, orientation)
        pools = build_pools(orientation)
        for affix in affixes:
            trials = r627.physical_fold_trials(by_type, affix, orientation)
            site = r627.site_trials(by_type, affix, orientation)
            # Perfect-signal counterfactual: every held-out trial of this affix
            # succeeds.  Each trial's own (pieces, success) entry sits inside its
            # matched pool, so under the counterfactual the affix's currently
            # failing trials are successes there too; the null's reach is
            # evaluated under that same counterfactual (P_reach_perfect), and
            # under the pools exactly as observed (P_reach_observed) for reference.
            flips: Counter = Counter()
            for t in trials:
                if not t["success"]:
                    flips[(t["fold"], t["length"], t["frequency_bin"])] += 1
            prod = 1.0
            prod_observed = 1.0
            empty_pool = False
            for t in trials:
                pool = pools[t["fold"]].get((t["length"], t["frequency_bin"]), [])
                if not pool:
                    empty_pool = True
                    break
                succ = sum(1 for _, s in pool if s)
                prod_observed *= succ / len(pool)
                prod *= min(len(pool), succ + flips[(t["fold"], t["length"], t["frequency_bin"])]) / len(pool)
            crow = committed_rows.get((orientation, affix))
            usable = int(crow["null_permutations_usable"]) if crow else (0 if empty_pool else r627.N_PERM)
            if empty_pool or usable == 0 or not trials:
                p_floor = 1.0
            else:
                p_floor = (usable * prod + 1) / (usable + 1)
            folds = len({t["fold"] for t in trials})
            sites = len({s for t in trials for s in t["sites"]})
            structural_ok = len(trials) >= 3 and folds >= 2 and sites >= 2 and len(site) >= 1
            affix_rows.append({
                "orientation": orientation, "affix": affix, "fold_trials": len(trials),
                "committed_fold_trials": crow["fold_trials"] if crow else None,
                "trials_match_committed": bool(crow) and crow["fold_trials"] == len(trials),
                "observed_successes": crow["fold_successes"] if crow else None,
                "observed_p": crow["p_productivity"] if crow else None,
                "observed_q": crow["q_productivity"] if crow else None,
                "p_perfect_signal_null_reach": prod,
                "p_null_reach_observed_pools": prod_observed,
                "p_resolution": 1 / (usable + 1) if usable else 1.0,
                "p_floor": p_floor,
                "structural_gates_achievable": structural_ok,
                "trial_folds": folds, "trial_sites": sites, "site_trials": len(site),
            })
    observed_p = {(r["orientation"], r["affix"]): r["p_productivity"] for r in committed627["rows"]}
    for r in affix_rows:
        others = [p for k, p in observed_p.items() if k != (r["orientation"], r["affix"])]
        r["q_floor_alone"] = bh_adjust([r["p_floor"]] + others)[0]
        r["q_floor_alone_rank1_bound"] = min(1.0, r["p_floor"] * m_tests)
    q_joint = bh_adjust([r["p_floor"] for r in affix_rows])
    for r, q in zip(affix_rows, q_joint):
        r["q_floor_joint"] = q
        r["passable_alone"] = r["q_floor_alone"] < 0.05 and r["structural_gates_achievable"]
        r["passable_joint"] = q < 0.05 and r["structural_gates_achievable"]
    n_match = sum(1 for r in affix_rows if r["trials_match_committed"])
    n_pass_alone = sum(1 for r in affix_rows if r["passable_alone"])
    n_pass_joint = sum(1 for r in affix_rows if r["passable_joint"])
    n_struct = sum(1 for r in affix_rows if r["structural_gates_achievable"])
    n_q_alone = sum(1 for r in affix_rows if r["q_floor_alone"] < 0.05)
    reported_pass = sum(1 for r in committed627["rows"] if r["productivity_gate"])
    say(f"  affix tests recomputed: {len(affix_rows)} (held-out trial counts match the committed "
        f"JSON for {n_match}/{len(affix_rows)})")
    para("Perfect-signal floor: p_floor = (usable x P_reach + 1) / (usable + 1), the expected p "
         "when every held-out trial succeeds, where P_reach = product over the affix's trials of "
         "the success rate of its matched null pool (the probability the null also attains the "
         "maximum score), evaluated under the same counterfactual -- the affix's own failing "
         "trials count as successes inside their pools, so P_reach is never an artificial zero -- "
         f"and usable = {r627.N_PERM:,} (hard resolution floor 1/(usable+1) = "
         f"{1/(r627.N_PERM+1):.2e}).  q_floor_alone = BH q of p_floor inserted among the other 99 "
         "OBSERVED p values (all observed q are 1.0); q_floor_joint = BH over all 100 floors "
         "(every affix perfect at once, the most favourable multiplicity scenario).  The "
         "structural gates (>=3 successes across >=2 folds and >=2 sites, >=1 leave-one-site-out "
         "success) are achievable iff the affix has that many held-out trials.")
    say("")
    say(f"  {'kind':<7s} {'affix':<5s} {'trials':>6s} {'obs':>4s} {'obs_p':>8s} {'P_reach':>9s} {'p_floor':>9s} "
        f"{'q_alone':>8s} {'q_joint':>8s} {'struct':>6s} {'passable':>9s}")

    def affix_line(r: dict[str, Any]) -> str:
        return (f"  {r['orientation']:<7s} {r['affix']:<5s} {r['fold_trials']:>6d} "
                f"{str(r['observed_successes']):>4s} {fmt(r['observed_p'], 4):>8s} "
                f"{r['p_perfect_signal_null_reach']:>9.2e} {r['p_floor']:>9.2e} "
                f"{r['q_floor_alone']:>8.2e} {r['q_floor_joint']:>8.2e} "
                f"{yn(r['structural_gates_achievable']):>6s} {yn(r['passable_alone']):>9s}")

    for r in sorted(affix_rows, key=lambda x: (x["p_floor"], x["orientation"], x["affix"]))[:20]:
        say(affix_line(r))
    say("  ...")
    for r in sorted(affix_rows, key=lambda x: (-x["p_floor"], x["orientation"], x["affix"]))[:8]:
        say(affix_line(r))
    say("")
    say(f"  affixes whose q<0.05 was achievable alone (perfect signal)     : {n_q_alone}/{len(affix_rows)}")
    say(f"  ... AND whose structural gates were achievable (passable alone): {n_pass_alone}/{len(affix_rows)}")
    say(f"  passable in the joint every-affix-perfect scenario             : {n_pass_joint}/{len(affix_rows)}")
    say(f"  structural gates achievable                                     : {n_struct}/{len(affix_rows)}")
    say(f"  reported passes (committed R627)                                : {reported_pass}/{m_tests}")
    unpassable_affixes = sorted(f"{r['orientation']}:{r['affix']}" for r in affix_rows if not r["passable_alone"])
    say(f"  affixes that could NOT have passed even with a perfect signal   : {len(unpassable_affixes)}"
        + (f"  ({', '.join(unpassable_affixes)})" if unpassable_affixes else ""))
    say("")
    summary["r627"] = {
        "tests": len(affix_rows), "committed_tests": m_tests, "trial_counts_match_committed": n_match,
        "q_below_0_05_achievable_alone": n_q_alone, "passable_alone": n_pass_alone,
        "passable_joint": n_pass_joint, "structural_gates_achievable": n_struct,
        "reported_passes": reported_pass, "unpassable_affixes": unpassable_affixes,
        "p_resolution_floor": 1 / (r627.N_PERM + 1),
        "min_p_floor": min(r["p_floor"] for r in affix_rows),
        "max_p_floor": max(r["p_floor"] for r in affix_rows),
        "rows": affix_rows,
    }

    # =================================================================
    # E.  R628
    # =================================================================
    say(BAR)
    say("E.  R628 -- FORMULA-GAP INDUCTION  (vacuous denominator)")
    say(SUB)
    r628 = load_module("r688_r628", BATTERY_SCRIPTS["r628"])
    committed628 = json.loads((ROOT / RESULTS_FILES["r628"]).read_text(encoding="utf-8"))
    # COPIED from R628.main(): candidate-occurrence collection over the ordered
    # documents (the module-level ordered_document / family / pieces are reused).
    ordered_docs: list[str] = []
    cand_artifacts: dict[str, set[str]] = defaultdict(set)
    n_cand_occ = 0
    for record in records:
        parsed = r628.ordered_document(record)
        if not parsed:
            continue
        lexical, selected = parsed
        anchor_positions = {pos for _, pos, _ in selected}
        ordered_docs.append(record.doc)
        for pos, token, fam in lexical:
            if pos in anchor_positions or fam:
                continue
            if not r628.pieces(token):
                continue
            cand_artifacts[token].add(record.artifact)
            n_cand_occ += 1
    frozen_ok = set(ordered_docs) == set(r628.FROZEN_ORDERED_DOCS)
    max_art = max((len(v) for v in cand_artifacts.values()), default=0)
    eligible = sum(1 for v in cand_artifacts.values() if len(v) >= 2)
    say(f"  ordered documents: {len(ordered_docs)} (matches frozen r623 set: {frozen_ok}; "
        f"committed: {committed628['ordered_documents']})")
    say(f"  non-anchor candidate word occurrences: {n_cand_occ}; distinct candidate words: "
        f"{len(cand_artifacts)}; max physical artifacts per word: {max_art}")
    say(f"  words on >=2 artifacts (eligibility threshold): {eligible}   "
        f"committed eligible_candidate_types: {committed628['eligible_candidate_types']}")
    para("Every recurring-candidate statistic in R628 (interval p, BH q, split replication, "
         "slot gate) is evaluated over an EMPTY candidate set.  Its verdict 'no recurring "
         "non-anchor word passes every gate' is 0 of 0: the round tested nothing and its "
         "negative carries no evidential weight about formula-gap words.")
    say("")
    summary["r628"] = {
        "ordered_documents": len(ordered_docs), "frozen_set_matches": frozen_ok,
        "candidate_occurrences": n_cand_occ, "distinct_candidate_words": len(cand_artifacts),
        "max_artifacts_per_word": max_art, "eligible_candidate_types": eligible,
        "committed_eligible_candidate_types": committed628["eligible_candidate_types"],
        "denominator_vacuous": eligible == 0 and committed628["eligible_candidate_types"] == 0,
    }

    # =================================================================
    # F.  CORRECTED HEADLINES + PRIOR-AUDIT CHECK
    # =================================================================
    say(BAR)
    say("F.  CORRECTED HEADLINES")
    say(SUB)
    census = {"r508": s508, "r518": s518, "r519": s519}
    for b in ("r508", "r518", "r519"):
        s = census[b]
        say(f"  {b.upper()}: reported '0 of {s['denominator']}'  ->  {s['headline']}; "
            f"testable fraction {s['testable_fraction']:.3f}; testable with same-length comparand "
            f"{s['testable_with_same_length_comparand']}")
    say(f"  R627: reported 0 of {m_tests} affixes pass  ->  {n_pass_alone} of {len(affix_rows)} could have "
        f"passed alone under a perfect signal ({n_pass_joint} jointly)")
    say("  R628: reported 'no word passes'  ->  0 of 0 candidate types tested (vacuous)")
    say("")
    say("  Prior-audit facts, checked against the numbers above ([OK] verified, [DIFFERS] corrected):")
    first508 = next(r for r in r508_recs if "gates" in r)
    first518 = next(r for r in r518_recs if "gates" in r)
    checks = [
        ("r508 has 26 candidates, 11 with proposed='' (auto-NULL)",
         len(r508.CANDIDATES) == 26 and sum(1 for c in r508.CANDIDATES if not c[1]) == 11),
        ("r508 gate is a 7-way conjunction",
         len(first508["gates"]) == 7),
        ("r508 pooled strict null at n=2 is 0.0532 (replicated bit-exactly)",
         repl508["2"]["replicated"] and round(ctx508.pooled_strict[2], 4) == 0.0532),
        ("2-syllable r508 items cannot pass",
         power_rows[0]["p_pass_as_implemented"] == 0.0),
        ("... because E[>=1 chance]=1.000 -- NO: the gate as implemented is P(>=1)<1, which "
         "PASSES at n=2 (0.9999998 < 1); the block comes from length>=3 and pool_strict_null<0.05",
         not e_audit["e_gate_passes_at_n2_as_implemented"]),
        ("r518 has 25 candidates and an 8-way gate",
         len(r518.CANDIDATES) == 25 and len(first518["gates"]) == 8),
        ("r518 has 11 auto-NULL items (8 without comparand + 3 unreadable *301 openers)",
         s518["classes"]["NO_COMPARAND"] == 11),
        ("I-DA-MA-TE / DA-MA-TE strict-match but fail external_non_circular",
         all(r["class"] == "MATCH_BUT_GATED" and "external_non_circular" in r["failed_gates"]
             for r in census_rows if r["battery"] == "r518"
             and r["candidate"] in ("I-DA-MA-TE", "DA-MA-TE"))),
        ("r519 requires n>=3; three of four operators are 2-syllable",
         sum(1 for op in r519.OPERATORS
             if len(r519.syllabify(r519.OPERATORS[op]["reading"])) == 2) == 3),
        ("KU-RO ~ ku-lu strict-matches and is rejected on length alone",
         kuro_strict and kuro_row["failed_gates"] == "length>=3"),
        ("r627 applies BH over 100 tests", m_tests == 100),
        ("r628 tested 0 recurring candidate types", committed628["eligible_candidate_types"] == 0),
    ]
    for text, ok in checks:
        say(f"    [{'OK' if ok else 'DIFFERS'}] {text}")
    summary["prior_audit_checks"] = [{"fact": t, "verified": bool(ok)} for t, ok in checks]
    say("")

    # =================================================================
    # G.  VERDICT
    # =================================================================
    testable_fraction = {b: census[b]["testable_fraction"] for b in census}
    power_n2 = {r["battery"]: r["p_pass_as_implemented"] for r in power_rows if r["n_syl"] == 2}
    min_power = {}
    for b in ("r508", "r518", "r519"):
        min_power[b] = min(r["p_pass_as_implemented"] for r in power_rows
                           if r["battery"] == b and r["n_syl"] >= 3)
    label, conds = verdict_label(testable_fraction, bool(anchors_failed_task), power_n2, min_power)
    label_four, _conds_four = verdict_label(testable_fraction, bool(anchors_failed_all), power_n2, min_power)
    say(BAR)
    say("VERDICT")
    say(SUB)
    say("  RULE: NEGATIVE_BATTERIES_UNDERPOWERED_RELABEL_AS_UNTESTED if (C1) the substantively-")
    say("        testable fraction < 0.5 in >=2 of the 3 reading batteries, OR (C2) any of the three")
    say("        task-specified accepted anchors fails R508's as-implemented stack, OR (C3)")
    say("        P(pass|true,n=2)=0 for both R508 and R519; NEGATIVE_BATTERIES_ADEQUATELY_POWERED")
    say("        if none of C1-C3 and min power over n=3..6 >= 0.8 for R508, R518 and R519; MIXED")
    say("        otherwise.")
    say(f"  C1 = {conds['C1_testable_fraction_below_half_in_two_batteries']}  "
        "(testable fractions: " + ", ".join(f"{b}={v:.3f}" for b, v in testable_fraction.items()) + ")")
    say(f"  C2 = {conds['C2_any_task_specified_anchor_fails_r508_stack']}  "
        f"(task-specified anchors rejected: {anchors_failed_task or 'none'}; with the supplementary "
        f"U-MI-NA-SI included: {anchors_failed_all or 'none'} -> label {label_four})")
    say(f"  C3 = {conds['C3_power_zero_at_n2_for_r508_and_r519']}  "
        "(P(pass|true,n=2): " + ", ".join(f"{b}={v:.3f}" for b, v in power_n2.items()) + ")")
    say("  min power n=3..6: " + ", ".join(f"{b}={v:.3f}" for b, v in min_power.items()))
    say(f"  LABEL: {label}")
    para("SUMMARY: the reading batteries' '0 of N' negatives are, for most of N, statements about "
         "the instrument (short candidates, common-word or uncertain-sign candidates, token-keyed "
         "circularity, missing comparands, length-mismatched comparands), not about the readings.  "
         "The corrected counts above are the ones that may be quoted.  No candidate is promoted; "
         "the 2-syllable strict matches (I-RA2, PA-DE, PI-SA, KU-RO~ku-lu/ko-lo/ho-lo, SA-RA2~sa-la) "
         "stay unadjudicated at a ~5% null rate, and the substrate posterior is unmoved.")
    say(BAR)
    say("END R688")
    say(BAR)

    # =================================================================
    # WRITE OUTPUTS
    # =================================================================
    census_cols = ["battery", "candidate", "hypothesis", "comparand", "n_syl", "comparand_n_syl",
                   "category", "reading", "strict_match", "loose_match", "class", "deciding_gate",
                   "reason", "failed_gates", "comparand_length_mismatch", "pooled_strict_null",
                   "pc_strict_null_mc", "pc_strict_null_exact", "battery_verdict_rerun"]
    write_tsv(OUT_CENSUS, census_cols, census_rows)
    power_cols = ["battery", "n_syl", "n_truths", "p_pass_as_implemented", "p_pass_r421_expectation_gate",
                  "p_strict_self_match", "p_pc_strict_lt_0_01_mc", "p_pc_strict_lt_0_01_exact",
                  "pooled_strict_null", "opaque_tokens_at_length", "p_ge1_chance_as_implemented",
                  "expected_chance_hits_r421", "p_family_null_lt_0_05", "p_family_null_lt_0_05_exact",
                  "gates_assumed_satisfied", "binding_gates"]
    write_tsv(OUT_POWER, power_cols, power_rows)
    control_out = []
    for row in control_rows + control_rows_518:
        flat = {k: v for k, v in row.items() if k != "gates"}
        flat["gates_passed"] = ";".join(f"{k}={yn(v)}" for k, v in row["gates"].items())
        control_out.append(flat)
    control_cols = ["stack", "anchor", "comparand", "task_specified", "in_corpus", "freq", "sites",
                    "n_syl", "sign_status", "reading", "loose_match", "strict_match",
                    "pc_strict_null_mc", "pc_strict_null_exact", "pooled_strict_null",
                    "p_ge1_chance_as_implemented", "expected_chance_hits_r421", "gates_passed",
                    "verdict_as_implemented", "rejecting_gates_as_implemented",
                    "verdict_r421_expectation_gate", "rejecting_gates_r421_expectation", "note"]
    write_tsv(OUT_CONTROLS, control_cols, control_out)

    summary.update({
        "census": {b: dict(census[b]) for b in census},
        "census_rows": census_rows,
        "e_gate_audit": e_audit,
        "power_by_length": power_rows,
        "positive_controls": control_rows,
        "positive_controls_r518_supplementary": control_rows_518,
        "anchors_failed_task_specified": anchors_failed_task,
        "anchors_failed_including_supplementary": anchors_failed_all,
        "anchors_failed_r421_expectation_gate": anchors_failed_r421,
        "anchors_failed_r518_stack": anchors_failed_518,
        "r519_kuro": {"strict_match_ku_lu": kuro_strict, "skeleton_match_ku_lu": kuro_loose,
                      "n_syl": 2, "rejecting_gate": kuro_row["failed_gates"],
                      "census_class": kuro_row["class"],
                      "full_lexicon_strict_null_n2": full_strict[2],
                      "all_total_class_strict_null_n2": cls_strict[("ALL/TOTAL", 2)],
                      "p_random_2sign_word_strict_matches_ku_lu": kuro_pc,
                      "family_null_KU_RO": fam_null["KU-RO"],
                      "status": "UNADJUDICATED; not a reading"},
        "r519_nulls": {"full_strict": full_strict, "full_loose": full_loose, "family": fam_null},
        "verdict": {"label": label, "conditions": conds, "testable_fraction": testable_fraction,
                    "power_n2": power_n2, "min_power_n3_to_6": min_power,
                    "label_with_supplementary_anchor": label_four,
                    "rule": ("UNDERPOWERED if C1 or C2 or C3; ADEQUATELY_POWERED if none and min power "
                             "n=3..6 >= 0.8 for r508/r518/r519; else MIXED")},
        "claim_ceiling": "changes no reading; re-labels evidentiary status of negatives only",
    })
    OUT_JSON.write_text(json.dumps(clean(summary), ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
    OUT_TXT.write_text("\n".join(_LINES) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
