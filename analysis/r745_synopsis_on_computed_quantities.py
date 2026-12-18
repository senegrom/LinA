"""
R745 -- THE SYNOPSIS ON COMPUTED QUANTITIES (registered: docs/R745_SYNOPSIS_ON_COMPUTED_QUANTITIES_REGISTRATION.md)
===================================================================================================================

Question. R712 rechecks thirty claims of the whole-corpus synopsis on the current corpus by reading fixed patterns in
the results files of their source rounds. R742 examined what those patterns read and found that some of it is not
computed on the corpus read: literal lines (C06's C, C12's two values), counts over the baseline's hard-coded
denominators (C10, C11, C13, C14), labels that the script prints unconditionally (the summary labels of C05 to C09,
the verdicts of C20 and C24); and patterns that cannot see another outcome, or read another block. Does each claim
hold on the current corpus when it is read on quantities that its source computes on the corpus read?

The registration governs: this script implements it, and where the two differ the registration is right. In short:
- The thirty claims and R712's criteria stay. Where R712's quantity is computed, it stays (C01 to C04, C15, C17,
  C18, C23, C25, C26, and the numbers of C05, C07, C08, C09). Where it is a literal or rests on a baseline constant,
  the computed line of the same results file takes its place (C05 to C09: the target's own computed verdict for
  the summary's literal label, C06: the computed C; C10, C11: the three counts over their own sum; C12: the computed
  share and sign count; C13: the corpus's own core; C14: the ceiling over the corpus's own universe).
- A label that the source derives by a rule (C05 to C09, C19, C21, C28, C29, C30) is read by a pattern that sees
  every branch, together with the numbers that the rule reads; the rule is applied again here, as a check of the
  reading. C27's row is read by a pattern that sees every status.
- C20 and C24 print their verdict whatever the run finds. They are read on the computed tests that the verdict
  cites: C20 on T1's result and on the tokens that T3's rule flags, C24 on section 3d's two statistics against
  their rewiring null.
- The Monte Carlo p values that enter a criterion or a label rule are tried at the two ends of their Wilson
  intervals at three standard errors, together, in every combination (the rule applied again each time): if the
  claim is met in one combination and not in another, the claim is ON_THE_LINE.
- C16 takes its status from R744's registered verdict. C22 is decided under R733's parser L (the user's decisions of
  2026-10-23 and 2026-10-26), by R733's own functions on its registered streams of 1,000,000 shuffles, the calls
  taken over three standard errors; R525's own parser stands beside it. C13 has two readings, the legacy reader's
  and R742's notation rule; where one fails and the other does not, TURNS_ON_NOTATION. For C10 and C11 the notation
  words' part is bounded, R572's tier of each after its v3 moves being unknown.
- Runs: R712's sandbox and run cache (a fresh interpreter under PYTHONHASHSEED 0, reads of the frozen baseline
  redirected to the corpus under test). No random number is drawn here beyond R733's seeded streams for C22.
- Statuses: HOLDS, HOLDS_MOVED, ON_THE_LINE, TURNS_ON_NOTATION, FAILS, NOT_COMPUTABLE, NOT_REPRODUCED, NOT_DECIDED
  (C16, C20). Verdict: SYNOPSIS_REVISED iff a claim FAILS; SYNOPSIS_UNVERIFIED_IN_PART iff otherwise a claim is
  ON_THE_LINE, TURNS_ON_NOTATION, NOT_COMPUTABLE, NOT_REPRODUCED or NOT_DECIDED; SYNOPSIS_HOLDS otherwise.

Modes: `--check` asserts the cited source lines and reads every registered quantity from the committed results
files (no run); `--table` prints the registration's table from the constants here; `--baseline` is a rehearsal of
the whole run with the baseline in the place of the current corpus (its outputs go into this round's run cache,
which the repository does not track; no file of the current corpus is opened); with no argument the registered
run, which stops unless the registration, the inputs and the corpora are the pinned files.
Outputs: reports/r745/synopsis_on_computed_quantities.json, reports/r745/claims.tsv,
analysis/r745_synopsis_on_computed_quantities_results.txt. Run caches: R712's (env LINA_R712_RUNS), R742's
(LINA_R742_RUNS) and this round's for C22 and the rehearsal (LINA_R745_RUNS; default data/intake/local/r745_runs,
gitignored).
Claim ceiling. Re-runs and re-reading of the programme's own statistics; no reading, value, name or affiliation.
Standard library only.
"""
from __future__ import annotations

import collections
import csv
import hashlib
import importlib.util
import io
import itertools
import json
import math
import os
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRATION = ROOT / "docs" / "R745_SYNOPSIS_ON_COMPUTED_QUANTITIES_REGISTRATION.md"
R712_SCRIPT = ROOT / "analysis" / "r712_synopsis_recheck.py"
R733_SCRIPT = ROOT / "analysis" / "r733_r525_notation_retest.py"
R742_SCRIPT = ROOT / "analysis" / "r742_claims_examined.py"
R712_REPORT = ROOT / "reports" / "r712" / "synopsis_recheck.json"
R712_CONTROLS = ROOT / "reports" / "r712" / "null_controls.tsv"
R744_REPORT = ROOT / "reports" / "r744" / "commodity_mix_by_date.json"
OUT_DIR = ROOT / "reports" / "r745"
OUT_JSON = OUT_DIR / "synopsis_on_computed_quantities.json"
OUT_TSV = OUT_DIR / "claims.tsv"
OUT_RESULTS = ROOT / "analysis" / "r745_synopsis_on_computed_quantities_results.txt"
RUNS_DIR = Path(os.environ.get("LINA_R745_RUNS", ROOT / "data" / "intake" / "local" / "r745_runs"))

BASELINE_SHA256 = "630abcd0b8aff0c1d36a5cdea92b475f906ff448bd6573292aa10d172f805bb4"
CURRENT_SHA256 = "2a2a7e7590348bfd26785b1a6743dab1b7b58b2b885f8559da6872065e8e5208"       # the layer as R743 left it
PINS = {        # text hashes (line ends LF), filled when the registration is fixed
    "registration": "e3e7f0696ef40e89020aceeac5dcaa8eb633ca4c67fb9bcd43deb9079075becc",
    "r712_script": "1c14b530815c213a6bf8d98d83aa0f589b5a01c39b805b6dc3a25eba41ee1851",
    "r733_script": "f664699563acafafdfa65358f0900f5ad75774d38f2b8e48140e06f8e727342d",
    "r742_script": "e14245116dddf1c78b805f8f30557bbf4950cd4ff0d5c82de0084d33ca25e48c",
    # one hash over the text hashes of each group: the 21 source scripts; their committed results files; what the
    # sources import or read beside the corpus (SUPPORT)
    "sources": "38d3c4caa476cba89ace051194667bee2a7f56057be2c2f2cf228fd82608a7cb",
    "committed_results": "a6b1534a97096b6dbaa83ccedfa81b8d5d1f822ef3b077c37bb1575dd445cc41",
    "support": "94246e1689e92d35d6eeb679e5e19a8b5189371083e3c66c43e96e84f2d0e916",
    "r712_report": "b9f7a021124a636af350e91f176ef8d85165c3bc84b4d9967a5bc98c69caa951",
    # R712's table of the null claims and their positive controls
    "r712_null_controls": "8a97fe6f08ed85f4d200f0273900dd99863b1effed2119bdd4bd2aaf3d5635f2",
    "r744_report": "005e6aa591189926a8bb0f0dec26528259d0e5d2c63000924462c857abf3c3d8",
}

# ------------------------------------------------------------------------------------------ registered constants
BAND_Z = 3.0                        # a Monte Carlo p is tried at the ends of its Wilson interval at this many s.e.
JOINT_ALL = 6                       # a claim with at most this many Monte Carlo p values has all of them tried together
JOINT_CAP = 10                      # with more p values that matter than this, the claim is ON_THE_LINE uncounted
C22_PARSER = "L"                    # R733's deciding parser
# What the 21 sources import or read beside the corpus: r559 and r572 import r490, which imports r476; r565 and
# r490 read the site's list of ideograms. R712's run key does not cover these files.
SUPPORT = ("analysis/r490_decipherment_scorecard.py", "analysis/r476_document_genre_typology.py",
           "data/lineara.xyz/ideograms.js")
STATUSES =("HOLDS", "HOLDS_MOVED", "ON_THE_LINE", "TURNS_ON_NOTATION", "FAILS", "NOT_COMPUTABLE", "NOT_REPRODUCED",
            "NOT_DECIDED")
UNVERIFIED = ("ON_THE_LINE", "TURNS_ON_NOTATION", "NOT_COMPUTABLE", "NOT_REPRODUCED", "NOT_DECIDED")
R744_TO_C16 = {"FLAT_WITHIN_POWER": "HOLDS", "DIFFERENCE_CONFOUNDED": "FAILS", "NOT_DECIDABLE": "NOT_DECIDED",
               "INSTRUMENT_FAIL": "NOT_DECIDED"}
N = r"(-?[0-9]+(?:\.[0-9]+)?(?:e-?[0-9]+)?)"            # a number, as R712 has it

# How each claim is read here against R712 (the registration's table).
READING = {
    "C01": "as R712", "C02": "as R712 (the first block: RAW slot sequences, by tablet)", "C03": "as R712",
    "C04": "as R712",
    "C05": "R712's numbers; the label is target 1's own computed verdict, not the summary's literal, with the "
           "interval that its rule reads",
    "C06": "the computed C of target 2 and its computed verdict, not the summary's literal 1.000 and label",
    "C07": "R712's numbers; the label is target 3's own computed verdict, with the interval that its rule reads",
    "C08": "R712's numbers; the label is target 5's own computed verdict, with the bound that its rule reads",
    "C09": "R712's number; the label is target 6's own computed verdict, with the interval that its rule reads",
    "C10": "the three counts of the TYPE row over their own sum, not over the baseline's 1237; the notation words' "
           "part is bounded",
    "C11": "the three counts of the TOKEN(lex) row over their own sum, not over the baseline's 3591; the notation "
           "words' part is bounded",
    "C12": "the computed share (6c) and the computed sign count (v3 SIGNS), not the header's literal line",
    "C13": "the corpus's own core minus the moved tokens over everything written, not 228 minus the moved tokens; "
           "a second reading sets the notation words aside",
    "C14": "the ceiling over the corpus's own universe, not over the baseline's 1237 and 3591",
    "C15": "as R712",
    "C16": "R744's registered verdict, not R458's site strata",
    "C17": "as R712; a certified block that is NON-TESTABLE gives no p (R712's pattern would read the next block's)",
    "C18": "as R712",
    "C19": "R712's three label strings, with the nine tests' p values and the rule applied again",
    "C20": "the computed tests behind the literal verdict: T1's result, and whether T3's rule flags a token beyond "
           "the two openers that the verdict's prose reads",
    "C21": "the label by a pattern that sees both branches and ignores line breaks, with the rule's two p values",
    "C22": "R525's four tests under R733's parser L, on R733's registered stream of 1,000,000 shuffles for each; "
           "R525's own parser beside it",
    "C23": "as R712",
    "C24": "section 3d's S1 and S2 against the rewiring null, which the literal verdict cites",
    "C25": "as R712", "C26": "as R712 (the first match: the Haghia Triada side)",
    "C27": "the status and the best value of U+10744's row, by a pattern that sees every status",
    "C28": "the verdict by a pattern that sees both branches, with the rule's p values (the BH table, H1's line)",
    "C29": "the verdict by a pattern that sees the three branches, with the rule's inputs (the anchors, the BH table, "
           "H1's line, H3's direction, the fraction count)",
    "C30": "the four verdict words and their p values, read apart",
}
# What a claim's status does not cover (printed with its row).
NOTES = {
    "C02": "the accuracy is that of one seeded split of the tablets, and the random baseline a mean of 200 shuffles "
           "per case; their sampling error is not tried",
    "C05": "the bounds of a bootstrap interval enter the criterion and the verdict's rule (its width too); their "
           "simulation error is not tried",
    "C06": "the verdict's line, C at least 0.999, is stricter than the criterion: one inversion fails the claim",
    "C07": "the bounds of a bootstrap interval enter the criterion and the verdict's rule (its width too); their "
           "simulation error is not tried",
    "C08": "the gap and its bound rest on a shuffle null of 300 replicates; its simulation error is not tried",
    "C09": "the verdict's rule reads a bootstrap interval of 2,000 resamples; its simulation error is not tried",
    "C10": "r572's counts follow its own simulated p values (which rider tags pass); those are not tried. R742's "
           "capture holds R572's tier of a notation word before its v3 moves, not after: the notation's part is "
           "bounded for the status",
    "C11": "r572's counts follow its own simulated p values (which rider tags pass); those are not tried. R742's "
           "capture holds R572's tier of a notation word before its v3 moves, not after: the notation's part is "
           "bounded for the status",
    "C12": "R742 examined the notation's part in the sign tally (24 sign names new by notation; the criterion holds "
           "on each of its figures); it is not read again here",
    "C13": "which of the two readings is the residue is the user's to decide (R742 left it open); R742's rule was "
           "written post hoc, on this number",
    "C14": "the criterion is `True`: the claim can hold or hold with a value moved, and cannot fail. The notation "
           "words are in its universe and in its floor too; no second reading is made",
    "C16": "R744's reading: the difference cannot be given to time or to place; a drift is not shown. Post hoc "
           "(R744): the call on the whole stratum is carried by one sign in one room, and the weakest leave-out "
           "holds only against a late stratum that includes Khania",
    "C17": "R726 ran R538's code on Linear B: its own localism test succeeds there in 14 of 20 samples of Linear A's "
           "size",
    "C18": "the two counts are counts of tests past a BH line on simulated p values; the single p values are not "
           "read, so the line is not tried",
    "C19": "R725 ran R528's code on Linear B at Linear A's size: its rule fires in 20 of 20 samples for the identity "
           "index, in 10 to 19 for the height class and in 0 to 5 for the back/front class",
    "C20": "a temporal reading of the slot has no code: r522 decides it in prose, for the two flagged openers alone. "
           "The two openers are the committed run's: a constant of this design. The null fraction in the effect is a "
           "simulation mean; its error is not tried",
    "C22": "R525's tests have no positive control (R688, R733): REJECTED and UNDETERMINED are not evidence of "
           "absence. The tests are run at R733's registered 1,000,000 shuffles, not at R525's own 20,000, at which "
           "H4's p on the current corpus is known to lie within three standard errors of its line (R743's report: "
           "0.0458 against 0.05)",
    "C24": "r558 states no numeric rule for its verdict (e); the line 0.05 is this round's",
    "C27": "J = 1/2 is an anchor that r507 fixes a priori (its lines 99, 580-581): the source does not test it",
    "C28": "r564 is keyed to one document, TY 2; H2's verdict word is taken from the per-test line (its p is "
           "analytic and its gate is a measure rate: neither is tried)",
    "C29": "r565 is keyed to one document, HT 31; anchor A2 and part of A1 have no corpus input",
}
# The criterion of each claim: R712's wherever its quantities stand; the same expression on the computed quantity
# where one takes a literal's or a constant's place; for C20 and C24 the criterion that this round registers.
CRITERION = {
    "C05": "lo > 13.5", "C06": "C >= 0.95", "C07": "lo >= 0.95", "C08": "lo > 0", "C09": "Q < 0.30",
    "C10": "read < 10 and func > 60", "C11": "func > 50", "C12": "share > 80", "C13": "residue_pct < 5",
    "C14": "True", "C17": "m0 >= 0.70 and cert_p > 0.05", "C19": "True",
    "C20": "t1 == 'ZERO' and new_flagged == '(none)'", "C21": "True",
    "C24": "s1_p > 0.05 and s2_p > 0.05", "C27": "True", "C28": "True", "C29": "True", "C30": "True",
}
# A criterion that is not met makes the claim FAIL, except where the source itself has no code for what follows.
UNMET_IS = {"C20": ("NOT_DECIDED", "the computed tests find what the verdict's prose has not read (a token of a "
                                   "temporal shape, or a flagged opener beyond the two): only a reading of the slot "
                                   "can decide, and that has no code")}
# The null claims among the thirty, each by the start of its claim in R712's table of null claims and positive
# controls (reports/r712/null_controls.tsv; read, not rerun). C16's control is R744's own.
CONTROL_OF = {
    "C17": "No certifiable orthographic site-localism", "C18": "No grammatical-number agreement",
    "C19": "No vowel harmony", "C20": "No calendar", "C21": "No traceable cross-document transaction flow",
    "C22": "No within-tablet entry-sort", "C23": "No receipt", "C24": "The archive tracks documents, not individuals",
    "C25": "Outside Haghia Triada the operators",
}
TOLERANCE = {       # for the quantities that this round defines (the others keep R712's)
    "C06": {"C": 0.02}, "C10": {"types": 30, "read": 1.0, "func": 1.0, "opaque": 1.0},
    "C11": {"tokens": 60, "read": 1.0, "func": 1.0, "opaque": 1.0}, "C12": {"share": 1.0, "read_signs_pct": 1.0},
    "C13": {"residue": 10, "residue_pct": 0.2}, "C14": {"ceiling_types_pct": 1.0, "ceiling_tokens_pct": 1.0},
    "C20": {"flagged_count": 0}, "C24": {"s1_obs": 1, "s2_obs": 1, "s1_p": 0.1, "s2_p": 0.1},
}
# Monte Carlo p values that enter a criterion: quantity -> the source's number of replicates
MC_CRITERION = {"C01": {"p": 20000}, "C17": {"cert_p": 3000}, "C23": {"p": 2000},
                "C24": {"s1_p": 2000, "s2_p": 2000}}
# R712's patterns that match more than once in a results file: the number of matches, of which the first is read
R712_MATCHES = {("C02", "acc"): 3, ("C02", "random"): 3, ("C26", "rho_claimed"): 2, ("C26", "p_claimed"): 2}
# A p whose order of computation depends on string hashing reproduces within Monte Carlo error only
MC_REPRODUCTION = {("C21", "p_br"): 2000}

# The source lines that the registration cites (file -> {line: its text, stripped}); asserted before anything is read.
SOURCE_LINES = {
    "r478_admin_entry_template": {
        96: "random.seed(478)",
        482: "def order_consistency(entries: List[Entry], use_hoist: bool, nperm: int = 20000) -> dict:",
        827: "add(f\"     C_obs = {oc['C_obs']:.4f}\")", 829: "f\"one-sided p = {oc['p_val']:.5f}\")"},
    "r485_predictive_validation": {
        592: 'add(f"     LEARNED-RULE exact-order acc    : {rule_correct}/{n} = {100*rule_acc:.1f}%")',
        989: 't1_raw_bt = task1(train_entries, test_entries, False, "BY-TABLET split", add)'},
    "r547_damage_survivorship_audit": {
        1349: 'w(f"     expected non-HT operator docs = {exp_ops:.1f}   observed = {k_obs}")',
        1460: 'w(f"  REPRODUCTION (gate A): {cA}/{tA} = {100.0 * cA / tA:.1f}% closed"'},
    "r527_arithmetic_error_typology": {
        582: 'add("  testable undamaged sections : %d   (R459/R489: 26)" % len(testable))',
        589: 'add("  Imperfect sections (residual != 0)         : %d" % len(imperfect))'},
    "r489_robustness_audit": {
        82: "B_BOOT = 5000          # bootstrap replicates (general)",
        83: "B_BOOT_HEAVY = 2000    # for the heavier MI / basket bootstraps",
        # target 1: the interval as printed, and the rule
        452: 'w("    %s" % fmt_ci(d, pct=True))', 458: 'lo, hi = d["lo"] * 100, d["hi"] * 100', 459: "width = hi - lo",
        460: "if width < 18 and lo > 45:", 461: 'verdict = "ROBUST"', 462: "elif width < 30:",
        463: 'verdict = "MODERATE"', 465: 'verdict = "FRAGILE / SMALL-N (wide CI)"',
        466: 'w("    VERDICT: %s" % verdict)',
        # target 2
        644: 'w("    >>> C = %.4f" % point)', 692: "if point >= 0.999:", 699: 'verdict = "MODERATE/see CI"',
        700: 'w("    VERDICT: %s" % verdict)',
        # target 3
        972: 'w("      %s" % fmt_ci(d_t))', 975: 'lo, hi = d_t["lo"], d_t["hi"]', 976: "width = hi - lo",
        977: "if lo > 0.95 and width < 0.06:",
        978: 'verdict = "ROBUST (tight CI, far above the C=0.5 random-order null)"', 979: "elif lo > 0.9:",
        980: 'verdict = "ROBUST-ish/MODERATE (lower bound well above 0.5)"', 982: 'verdict = "MODERATE"',
        983: 'w("      VERDICT: %s" % verdict)',
        # target 5
        1360: "gap_lo = gap - 1.96 * gap_se",
        1365: 'w("      (%.4f) in quadrature -> gap SE=%.4f, ~95%% CI [%.4f, %.4f]."', 1372: "if gap_lo > 0.4:",
        1375: "elif gap_lo > 0.1:", 1376: 'verdict = "MODERATE (gap positive throughout but smaller)"',
        1378: 'verdict = "FRAGILE (gap CI approaches 0)"', 1379: 'w("    VERDICT: %s" % verdict)',
        # target 6
        1604: 'w("    %s" % fmt_ci(dQ))', 1629: 'lo, hi = dQ["lo"], dQ["hi"]', 1630: "width = hi - lo",
        1631: "if width > 0.12 or lo < 0.10:", 1637: 'verdict = "MODERATE"', 1638: 'w("    VERDICT (Q): %s" % verdict)',
        # the summary's literals, which this round does not read
        1685: '"FRAGILE / SMALL-N"))',
        1687: '% ("Libation order C", "1.000 [no inversions]", "ROBUST-VALUE / SMALL-N"))', 1690: '"ROBUST"))',
        1700: '"ROBUST"))', 1703: '"FRAGILE / WIDE"))'},
    "r572_coverage_v3": {
        1076: 'w("    SIGNS  291 = 120 READ (41.2%) / 86 FUNC / 85 OPAQUE; READ signs carry 85.8% of occ")',
        1726: "n = 1237", 1727: "k = 3591", 1736: '("TYPE", n, tcv3["READ"], pct(tcv3["READ"], n),',
        1742: '("TOKEN(lex)", k, kcv3["READ"], pct(kcv3["READ"], k),',
        1851: 'w("    v3 SIGNS %d = %d READ (%.1f%%) / %d FUNCTION (%.1f%%) / %d OPAQUE (%.1f%%)" %',
        1957: "oo_remaining = 228 - oo_moved",
        1973: 'w("        -> %d of the 228 OO tokens are no longer opaque; the open-" %',
        2012: 'w("      -> opacity floor %d types (%.1f%% of 1237) / %d tokens (%.1f%%);" %',
        2016: "(1237 - f1_3 - f2_3, pct(1237 - f1_3 - f2_3, 1237),", 2017: "pct(3591 - floor_tok3, 3591)))",
        2027: 'w("  6c. PRONOUNCEABILITY: v3 READ signs carry %.1f%% of sign occurrences" %'},
    "r538_orthographic_standardization": {
        34: "NPERM = 3000          # >= 2000 required", 880: "if not wt or not ct:",
        881: "w('     NON-TESTABLE: within-site cross-doc pairs=%d, cross-site '",
        906: "w('     p(localism, within>cross) = %s   p(two-sided) = %s'",
        915: "site_test(formula_cert, 'M0', 'FORMULA-CERTIFIED families (identity certain)')"},
    "r532_number_agreement_test": {1586: "n_cons_q = sum(1 for q in qcons if q < 0.05)",
                                   1597: 'w("     none testable (no marker recurs across families)")'},
    "r528_vowel_harmony_ocp": {
        95: "R_PERM = 2000          # replicates per null (>=2000 required)",
        477: "def verdict_word(res, key, alpha=0.01):", 479: "if o != o:", 480: 'return "NO DATA"',
        481: "if phi < alpha:", 482: 'return "EXCESS (harmony-like)"', 483: "if plo < alpha:",
        484: 'return "DEFICIT (dissimilation-like)"', 485: 'return "NULL (within chance band)"'},
    "r522_calendar_temporal_test": {
        290: "if not any_shape:", 291: 'emit("RESULT: ZERO LinA tokens of any LinB temporal-lexeme shape.  No me-no,")',
        296: 'emit("RESULT: shape hit(s) above -- inspect; treat as NON-equation unless they")',
        377: "p = (ge + 1) / (n_sim + 1)", 394: "r = slot0_test(t, n_sim=20000)",
        401: "artifact = op > 0 and onetok / op >= 0.5", 405: "elif p < 0.01 and of - nf >= 0.30:",
        407: "flagged_temporal.append((t, of, nf, p))",
        419: 'emit("   --> INTERPRETATION CHECK.  Concentration alone is NOT a calendar;")',
        420: 'emit("   the slot must be TEMPORAL.  See T-interp below for each.")', 422: 'emit("   (none)")',
        567: 'emit("VERDICT: NULL.  No calendar, no month-list, no year/dating formula, no")'},
    "r520_cross_document_linkage": {
        389: 'name_set = {nseq[i] for i in range(n) if cls[i] == "PN"}', 632: "for _ in range(5000):", 770: "B = 2000",
        897: "rng = random.Random(SEED * 300000 + b)",
        1230: "exact_signal = (p_ex2 < 0.05)", 1231: "bridge_signal = (p_br < 0.05)",
        1236: '"snapshots") if not (exact_signal or bridge_signal) else ('},
    "r555_khania_tablet_archive": {63: "B = 2000           # generic permutation / bootstrap budget"},
    "r558_kiro_debtor_prosopography": {
        54: "B_PERM = 2000", 1256: "for b in range(B_PERM):",
        1287: "phi = (1 + sum(1 for v in null if v >= obs)) / (len(null) + 1)",
        1299: '"sits on.  So a positive result would mean debtors recur across "',
        1300: '"arrears documents MORE than their general (hub) recurrence predicts "',
        1301: '"-- i.e., the arrears office disproportionately tracks individuals."',
        1308: 'w("  %-45s obs=%2d  null=%.2f+-%.2f  p(>=obs)=%.4f  p(<=obs)=%.4f"',
        1635: 'wpar("VERDICT (e): NO cross-document individual tracking.  The strict "'},
    "r552_survivorship_corrected_economy": {
        1652: 'for side, arches in (("HT", ["HT"]), ("non-HT", ["KH", "ZA", "PH", "MA",'},
    "r507_fraction_value_tests": {
        99: "J_VALUE = Fraction(1, 2)", 580: "if g == J_SIGN:",
        581: 'return "ANCHOR", J_VALUE, "fixed a priori (R419/R451)"', 607: "if best_c >= 2:",
        624: 'str(val) if val is not None else "--",', 625: 'str(ev) if ev is not None else "(none)",'},
    "r564_target_309family": {
        64: "B = 4000", 558: 'TY = RECS["TY2"]',
        980: "p_rejWHO = (sum(1 for v in sim_who if v >= llr_obs - 1e-12) + 1) / (B + 1)",
        981: "p_rejWHAT = (sum(1 for v in sim_what if v <= llr_obs + 1e-12) + 1) / (B + 1)",
        984: 'PVALS["H1"] = p_rejWHO', 996: 'verdict_h1 = ("PASS" if (p_rejWHO <= 0.05 and p_rejWHAT > 0.05)',
        1015: "p_h2 = (1.0 - p_measure) ** n_q", 1017: 'PVALS["H2"] = p_h2',
        1051: 'verdict_h2 = ("UNDERPOWERED" if p_measure < 0.26 else', 1052: '("PASS" if p_h2 <= 0.05 else "FAIL"))',
        1109: 'PVALS["H3c"] = p_h3c', 1152: 'PVALS["H4"] = p_h4',
        1167: 'verdict_h4 = "PASS" if p_h4 <= 0.05 else "FAIL"',
        1210: 'PVALS["H5"] = p_h5_sim', 1222: 'verdict_h5 = "PASS" if p_h5_sim <= 0.05 else "FAIL"',
        1238: "adj = bh_adjust(PVALS)", 1360: "surv = {k: (adj[k] <= 0.05) for k in PVALS}",
        1364: '"(BH-ok)" if surv.get(k) and verdicts[k] == "PASS" else "")',
        1367: 'core = (verdicts["H5"] == "PASS" and surv["H5"] and',
        1369: 'aux = sum(1 for k in ("H2", "H4") if verdicts[k] == "PASS" and surv[k])',
        1370: "if core and aux >= 1:", 1373: 'w("VERDICT: the *309-family is a MUSTER-PARADIGM CATEGORY HEAD --")',
        1388: 'w("VERDICT: the registered adjudication rule was NOT met (see per-test")'},
    "r565_target_815family": {
        69: "B = 4000", 1172: 'PVALS["H1"] = p_rejWHO',
        1198: "contradict_h1 = (p_rejWHAT <= 0.05 and p_rejWHO > 0.05)",
        1223: 'k_frac = sum(1 for r in fam_rows if r["q"] is not None and r["frac"])', 1233: 'PVALS["H2"] = p_h2',
        1243: 'w("  family: k=%d fractions on n=%d quantified rows (integer-only column)." % (k_frac, n_q))',
        1273: "p_h3, obs_r3, exp_r3 = rank_sum_perm(big3, entry_vals, B, rng)", 1274: "dir_high = obs_r3 > exp_r3",
        1284: 'w("  HIGH = %s ; two-sided perm p = %.4f" % (dir_high, p_h3))',
        1322: 'verdict_h3 = "PASS" if (p_h3 is not None and p_h3 <= 0.05 and dir_high) else "FAIL"',
        1356: 'PVALS["H3c"] = p_h3c', 1384: "p_h4 = r_init ** 3", 1388: 'PVALS["H4"] = p_h4',
        1421: "adj = bh_adjust(PVALS)",
        1556: 'surv = {k: (adj[k] <= 0.05 and verdicts[k] == "PASS") for k in PVALS}',
        1565: "cond_i = a1_ok and a2_ok", 1566: 'cond_ii = surv.get("H3", False)',
        1567: "cond_iii = (not contradict_h1) and (k_frac == 0)", 1569: "if cond_i and cond_ii and cond_iii:",
        1571: 'w("VERDICT: the *815-family is a QUANTIFIED VESSEL-IDEOGRAM-CLASS HEAD")',
        1597: "elif cond_i and cond_iii:",
        1598: 'w("VERDICT: vessel-ideogram-class, pictorial anchor (r505-inherited);")',
        1604: 'w("VERDICT: the registered adjudication rule was NOT met (see anchors and")'},
    "r567_target_whotags": {
        65: "B_SIM = 2000           # generative simulations (H3-H6)",
        1200: '(name_h[tg], tg, "PASS(non-person volume)" if p_exc[tg] <= 0.05 else "FAIL",'},
}

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)


def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def text_sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _load(name: str, path: Path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def r712():
    return _load("r712_for_r745", R712_SCRIPT)


def current_corpus() -> Path:
    """The current corpus, as R712 names it (r712.CURRENT): this script is one of its readers."""
    return r712().CURRENT


def claim_of(cid: str) -> dict:
    return next(c for c in r712().CLAIMS if c["id"] == cid)


CLAIM_IDS = tuple(f"C{n:02d}" for n in range(1, 31))


def sources() -> list:
    return sorted({c["source"] for c in r712().CLAIMS})


def fingerprint(paths: list) -> str:
    """One hash over the text hashes of the given files, in the given order."""
    return hashlib.sha256("|".join(f"{p.name}:{text_sha(p)}" for p in paths).encode("utf-8")).hexdigest()


def source_scripts() -> list:
    return [ROOT / "analysis" / f"{s}.py" for s in sources()]


def committed_results() -> list:
    return [ROOT / "analysis" / f"{s}_results.txt" for s in sources()]


def support_files() -> list:
    return [ROOT / p for p in SUPPORT]


# ------------------------------------------------------------------------------------------------- small readers
def wilson(p: float, n: int, z: float = BAND_Z) -> tuple:
    """The Wilson score interval of a Monte Carlo p read as a proportion of n replicates: the true proportions from
    which the printed p lies within z of their own standard errors."""
    d = 1.0 + z * z / n
    centre = (p + z * z / (2.0 * n)) / d
    half = z * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n)) / d
    return max(0.0, centre - half), min(1.0, centre + half)


def bh_adjust(pvals: dict) -> dict:
    """Benjamini-Hochberg adjusted p values, as r564 (its lines 353-364) and r565 (361-371) compute them."""
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m, adj, prev = len(items), {}, 1.0
    for rank in range(m, 0, -1):
        name, p = items[rank - 1]
        prev = adj[name] = min(prev, p * m / rank)
    return adj


def reading(q: dict, info: dict = None, problems: list = (), ps: dict = None, mc: dict = None, at=None,
            units: dict = None, rule: str = "", checks: list = ()) -> dict:
    """What a results text gives for a claim. q: its quantities. ps: the p values that enter its criterion or its
    label rule, as printed; mc: of those the Monte Carlo ones, with the source's number of replicates; at(changes):
    the quantities that the rule gives with some of the p values changed; units: half a unit of each p's last
    printed digit; checks: what else of the rule the text shows, each as (what, holds)."""
    return {"q": q, "info": info or {}, "problems": list(problems), "ps": dict(ps or {}), "mc": dict(mc or {}),
            "at": at, "units": dict(units or {}), "rule": rule, "checks": [list(c) for c in checks]}


def q_at(r: dict, changes: dict) -> dict:
    """The claim's quantities with some of its p values changed (the rule applied again)."""
    return {**r["q"], **(r["at"](changes) if r["at"] else {})}


def rule_consistent(r: dict) -> bool:
    """Whether the rule, applied here to the printed p values, gives the printed quantities (or gives them with one
    p moved by half a unit of its last printed digit: a p printed exactly at a line), and the other checks hold."""
    if not all(ok for _what, ok in r["checks"]):
        return False
    if r["at"] is None or q_at(r, {}) == dict(r["q"]):
        return True

    def but(q: dict, name: str) -> dict:                    # a quantity that is itself the number moved is left out
        return {k: v for k, v in q.items() if not (k == name and isinstance(r["q"][k], float))}
    return any(but(q_at(r, {name: p + sign * r["units"].get(name, 0.0)}), name) == but(r["q"], name)
               for name, p in r["ps"].items() for sign in (-1.0, 1.0))


def pick(text: str, pattern: str, what: str, problems: list, count: int = 1, take: int = 0):
    """The match of a pattern that must match `count` times (re.M); None, with a problem noted, otherwise."""
    ms = list(re.finditer(pattern, text or "", re.M))
    if len(ms) != count:
        problems.append(f"{what}: the pattern matches {len(ms)} time(s), {count} registered")
        return None
    return ms[take]


def number(m, group: int = 1):
    if m is None:
        return None
    try:
        return float(m.group(group))
    except (ValueError, TypeError):
        return None


def half_unit(printed: str) -> float:
    """Half a unit of the last printed digit of a number ('0.956' -> 0.0005; '9.06e-02' -> 0.00005)."""
    mant, _, exp = printed.lower().partition("e")
    decimals = len(mant.split(".")[1]) if "." in mant else 0
    return 0.5 * 10.0 ** (-decimals + (int(exp) if exp else 0))


def squash(s: str) -> str:
    return " ".join(s.split())


def plain(text) -> str:
    """A text as UTF-8 holds it: a character that UTF-8 cannot hold (half a surrogate pair out of an error's text)
    becomes its escape, here, so that the report, the table and the results text hold the same string."""
    return str(text).encode("utf-8", "backslashreplace").decode("utf-8")


def brief(text, n: int = 300) -> str:
    """An error's text on one line, in at most n characters with its end kept (a traceback ends with the error)."""
    s = squash(plain(text))
    return s if len(s) <= n else s[:60] + " ... " + s[-(n - 65):]


def last_line(text) -> str:
    """The last line of an error's text that is not blank (of a traceback: the error itself)."""
    lines = [x.strip() for x in plain(text or "").splitlines() if x.strip()]
    return lines[-1][:200] if lines else "(no text)"


def read_as_r712(cid: str, text: str, keep: tuple = None) -> dict:
    """R712's own quantities of a claim (all, or those of `keep`), each by R712's pattern, which must match as often
    as registered; the first match is read, as R712 reads it."""
    c = claim_of(cid)
    q, problems = collections.OrderedDict(), []
    for name, (pattern, kind, _tol) in c["q"].items():
        if keep is not None and name not in keep:
            continue
        m = pick(text, pattern, f"{cid}.{name}", problems, count=R712_MATCHES.get((cid, name), 1))
        if m is None:
            q[name] = None
        elif kind == "num":
            q[name] = number(m)
            if q[name] is None:
                problems.append(f"{cid}.{name}: not a number")
        else:
            q[name] = squash(m.group(1))
    for name, expr in c.get("derived", {}).items():
        try:
            q[name] = eval(expr, {"__builtins__": {}}, dict(q))  # noqa: S307 -- R712's fixed expressions
        except Exception:  # noqa: BLE001
            q[name] = None
    r = reading(q, problems=problems)
    names = MC_CRITERION.get(cid)
    if names and all(q.get(k) is not None for k in names):
        r.update(ps={k: q[k] for k in names}, mc=dict(names), at=lambda changes: dict(changes),
                 rule="the criterion with the p changed")
    return r


def read_c02(text: str) -> dict:
    r = read_as_r712("C02", text)
    head = list(re.finditer(r"^\s*\[BY-TABLET split; RAW slot sequences\]\s*$", text or "", re.M))
    first = re.search(claim_of("C02")["q"]["acc"][0], text or "", re.M)
    if len(head) != 1 or not first or not (head[0].end() < first.start()
                                            and "[BY-" not in text[head[0].end():first.start()]):
        r["problems"].append("C02: the first block is not the RAW by-tablet block")
    return r


def read_c26(text: str) -> dict:
    r = read_as_r712("C26", text)
    ms = list(re.finditer(claim_of("C26")["q"]["rho_claimed"][0], text or "", re.M))
    if len(ms) == 2 and "non-HT observed" not in text[ms[0].end():ms[1].start()]:
        r["problems"].append("C26: the first match is not the Haghia Triada side")
    return r


def r489_sections(text: str) -> dict:
    parts = re.split(r"^TARGET (\d)\.", text or "", flags=re.M)
    return {int(parts[i]): parts[i + 1] for i in range(1, len(parts) - 1, 2)}


def verdict_category(v: str) -> str:
    """The category of a computed verdict line: its text up to the first ': ' or ' -- ' (what follows carries
    numbers of the run or a comment)."""
    for sep in (": ", " -- "):
        v = v.split(sep, 1)[0]
    return squash(v)


R489_TARGET = {"C05": 1, "C06": 2, "C07": 3, "C08": 5, "C09": 6}
R489_NUMBERS = {"C05": ("point", "lo"), "C06": (), "C07": ("C", "lo"), "C08": ("gap", "lo"), "C09": ("Q",)}
# a bootstrap interval as r489's fmt_ci prints it (its lines 172-179): the point, then the interval, or the one
# value of a degenerate bootstrap
R489_CI = (r"point=(-?[0-9.]+)%?\s+(?:95% CI \[(-?[0-9.]+), (-?[0-9.]+)\]|\[DEGENERATE: all \d+ resamples identical "
           r"= (-?[0-9.]+)%?\])")
R489_INPUT = {      # the line of a target's section with what its verdict's rule reads
    "C05": r"CLUSTER BOOTSTRAP over tablets \(ratio of pooled closed/testable\):\s*\n\s*" + R489_CI,
    "C07": r"\(b\) CLUSTER bootstrap over tablets \(the honest CI\):\s*\n\s*" + R489_CI,
    "C08": r"gap SE=[0-9.]+, ~95% CI \[(-?[0-9.]+), (-?[0-9.]+)\]\.",
    "C09": r"CLUSTER BOOTSTRAP over tablets -- modularity Q \(B=\d+\):\s*\n\s*" + R489_CI,
}


def r489_verdict(cid: str, x: dict) -> str:
    """The category of the verdict that r489's rule gives a target from the numbers that it reads (r489:458-465,
    692-699, 975-982, 1360 with 1372-1378, 1629-1637)."""
    if cid == "C06":
        return "ROBUST-IN-VALUE but SMALL-N" if x["C"] >= 0.999 else "MODERATE/see CI"
    if cid == "C08":
        return ("ROBUST (jackknife gap CI entirely positive and well clear of 0; the raw MI is large-N and tightly "
                "estimated)" if x["gap_lo"] > 0.4 else "MODERATE (gap positive throughout but smaller)"
                if x["gap_lo"] > 0.1 else "FRAGILE (gap CI approaches 0)")
    lo, width = x["ci_lo"], x["ci_hi"] - x["ci_lo"]
    if cid == "C05":                                        # in percent
        return "ROBUST" if (width < 18 and lo > 45) else "MODERATE" if width < 30 else "FRAGILE / SMALL-N (wide CI)"
    if cid == "C07":
        return ("ROBUST (tight CI, far above the C=0.5 random-order null)" if (lo > 0.95 and width < 0.06)
                else "ROBUST-ish/MODERATE (lower bound well above 0.5)" if lo > 0.9 else "MODERATE")
    return "FRAGILE/WIDE" if (width > 0.12 or lo < 0.10) else "MODERATE"         # C09


def read_r489(cid: str, text: str) -> dict:
    """C05, C07, C08, C09: R712's numbers of the summary row (computed), and the computed verdict of the target's own
    section in place of the row's literal label. C06: the computed C and verdict of target 2. With the numbers that
    the verdict's rule reads, as the section prints them; the rule is applied to them again."""
    target = R489_TARGET[cid]
    r = read_as_r712(cid, text, keep=R489_NUMBERS[cid])
    sec = r489_sections(text).get(target)
    if sec is None:
        r["problems"].append(f"{cid}: no section TARGET {target}")
        r["q"]["verdict"] = None
        return r
    inputs = collections.OrderedDict()
    if cid == "C06":
        m = pick(sec, r">>> C = " + N, "C06.C", r["problems"])
        r["q"]["C"] = inputs["C"] = number(m)
        pairs = pick(sec, r"concordant / discordant pairs\s*:\s*(\d+) / (\d+)", "C06.pairs", r["problems"])
        if pairs:
            r["info"].update(concordant=int(pairs.group(1)), discordant=int(pairs.group(2)))
    elif cid == "C08":
        m = pick(sec, R489_INPUT[cid], "C08.gap_interval", r["problems"])
        inputs["gap_lo"] = number(m, 1)
        r["info"]["gap_hi"] = number(m, 2)
    else:
        m = pick(sec, R489_INPUT[cid], f"{cid}.interval", r["problems"])
        degenerate = bool(m) and m.group(4) is not None
        inputs["ci_lo"], inputs["ci_hi"] = number(m, 4 if degenerate else 2), number(m, 4 if degenerate else 3)
        r["info"]["degenerate_bootstrap"] = degenerate
    m = pick(sec, r"^\s*VERDICT(?: \(Q\))?: (.+?)\s*$", f"{cid}.verdict", r["problems"])
    r["q"]["verdict"] = verdict_category(m.group(1)) if m else None
    if any(v is None for v in inputs.values()):
        if not r["problems"]:
            r["problems"].append(f"{cid}: a number that the verdict's rule reads is not a number")
        return r

    def at(changes: dict) -> dict:
        x = {**inputs, **changes}
        return {"verdict": r489_verdict(cid, x), **({"C": x["C"]} if cid == "C06" else {})}
    r.update(ps=inputs, at=at, units={k: 5e-5 for k in inputs},
             rule="r489's rule for the target's verdict, on the numbers that its section prints")
    return r


COVERAGE_ROW = {"C10": r"^\s*TYPE\s+\d+\s+(\d+) \([^)]*\)\s+(\d+) \([^)]*\)\s+(\d+) \(",
                "C11": r"^\s*TOKEN\(lex\)\s+\d+\s+(\d+) \([^)]*\)\s+(\d+) \([^)]*\)\s+(\d+) \("}


def coverage_counts(cid: str, text: str, problems: list):
    m = pick(text, COVERAGE_ROW[cid], f"{cid}.row", problems)
    return tuple(int(x) for x in m.groups()) if m else None


def read_coverage(cid: str, text: str) -> dict:
    """C10, C11: the three computed counts of the row over their own sum."""
    problems = []
    c = coverage_counts(cid, text, problems)
    total = "types" if cid == "C10" else "tokens"
    if not c or not sum(c):
        return reading(collections.OrderedDict([(total, None), ("read", None), ("func", None), ("opaque", None)]),
                       problems=problems or [f"{cid}: the row holds no count"])
    n = sum(c)
    q = collections.OrderedDict([(total, float(n)), ("read", 100.0 * c[0] / n), ("func", 100.0 * c[1] / n),
                                 ("opaque", 100.0 * c[2] / n)])
    return reading(q, info={"counts": {"read": c[0], "function": c[1], "opaque": c[2]}}, problems=problems)


def read_c12(text: str) -> dict:
    m712, problems = r712(), []
    sh = pick(text, m712.D8_SHARE, "C12.share", problems)
    sg = pick(text, m712.D8_SIGNS, "C12.signs", problems)
    q = collections.OrderedDict([("share", number(sh)), ("read_signs_pct", number(sg, 3))])
    info = {"signs": int(sg.group(1)), "read_signs": int(sg.group(2))} if sg else {}
    return reading(q, info=info, problems=problems)


def read_c13(text: str) -> dict:
    """The legacy reader's residue on the corpus's own core: the core that R572's gate prints, minus the tokens that
    its v3 moves, over the lexical tokens and numerals of its stream (R712's D6)."""
    m712, problems = r712(), []
    st = pick(text, m712.D6_STREAM, "C13.stream", problems)
    oo = pick(text, m712.D6_CORE, "C13.core", problems)
    mv = pick(text, m712.D6_MOVED, "C13.moved", problems)
    pr = pick(text, m712.D6_PRINTED, "C13.printed", problems)
    if not (st and oo and mv):
        return reading(collections.OrderedDict([("residue", None), ("residue_pct", None)]), problems=problems)
    lex, num = (int(st["glex"]), int(st["gnum"])) if st["st"] == "FAIL" else (int(st["lex"]), int(st["num"]))
    tok, typ = (int(oo["gtok"]), int(oo["gtyp"])) if oo["st"] == "FAIL" else (int(oo["tok"]), int(oo["typ"]))
    moved, allw = int(mv.group(1)), lex + num
    res = tok - moved
    q = collections.OrderedDict([("residue", float(res)), ("residue_pct", 100.0 * res / allw)])
    info = {"core_tokens": tok, "core_types": typ, "oo_moved": moved, "everything_written": allw,
            "printed_by_r572": {"residue": int(pr.group(2)), "residue_pct": float(pr.group(4))} if pr else None}
    return reading(q, info=info, problems=problems)


def read_c14(text: str) -> dict:
    problems = []
    fl = pick(text, r"-> opacity floor (\d+) types \([0-9.]+% of 1237\) / (\d+) tokens \([0-9.]+%\);", "C14.floor",
              problems)
    types, tokens = coverage_counts("C10", text, problems), coverage_counts("C11", text, problems)
    if not (fl and types and tokens and sum(types) and sum(tokens)):
        return reading(collections.OrderedDict([("ceiling_types_pct", None), ("ceiling_tokens_pct", None)]),
                       problems=problems)
    t, k, ft, fk = sum(types), sum(tokens), int(fl.group(1)), int(fl.group(2))
    q = collections.OrderedDict([("ceiling_types_pct", 100.0 * (t - ft) / t),
                                 ("ceiling_tokens_pct", 100.0 * (k - fk) / k)])
    return reading(q, info={"types": t, "tokens": k, "floor_types": ft, "floor_tokens": fk}, problems=problems)


def read_c17(text: str) -> dict:
    """m0 and m1 as R712; cert_p from the certified block alone: a block that is NON-TESTABLE has no p."""
    r = read_as_r712("C17", text, keep=("m0", "m1"))
    head = pick(text, r"^\s*\[FORMULA-CERTIFIED families \(identity certain\) \| mode M0\]\s*$", "C17.block",
                r["problems"])
    r["q"]["cert_p"] = None
    if head:
        block = re.split(r"^\s*(?:\[|$)", text[head.end():].lstrip("\n"), maxsplit=1, flags=re.M)[0]
        if "NON-TESTABLE" in block:
            r["problems"].append("C17.cert_p: the certified block is NON-TESTABLE on this corpus")
        else:
            m = pick(block, r"p\(localism, within>cross\) = " + N, "C17.cert_p", r["problems"])
            r["q"]["cert_p"] = number(m)
    if r["q"]["cert_p"] is not None:
        r.update(ps={"cert_p": r["q"]["cert_p"]}, mc=dict(MC_CRITERION["C17"]), at=lambda changes: dict(changes),
                 rule="the criterion with the p changed")
    return r


C19_ROWS = {"identity": "identity", "back/front": "cls", "height": "height"}
C19_ALPHA, C19_R = 0.01, 2000


def c19_label(p_hi: float, p_lo: float) -> str:
    """r528's verdict_word (alpha 0.01; the excess is looked at first)."""
    if p_hi < C19_ALPHA:
        return "EXCESS (harmony-like)"
    if p_lo < C19_ALPHA:
        return "DEFICIT (dissimilation-like)"
    return "NULL (within chance band)"


def read_c19(text: str) -> dict:
    r = read_as_r712("C19", text)
    pat = (r"^\s*(identity|back/front|height)\s+NULL-([123]): obs=([0-9.]+) null=([0-9.]+)\+-([0-9.]+) z=(\S+) "
           r"p_hi=([0-9.]+) p_lo=([0-9.]+) -> (.+?)\s*$")
    block = re.split(r"^\s*VOWELS \(types\):\s*$", text or "", maxsplit=1, flags=re.M)
    rows = list(re.finditer(pat, block[1].split("CONSONANTS", 1)[0], re.M)) if len(block) == 2 else []
    if len(rows) != 9:
        r["problems"].append(f"C19: {len(rows)} rows of the nine type-level tests, 9 registered")
        return r
    ps, printed, tests = collections.OrderedDict(), collections.defaultdict(dict), []
    for m in rows:
        name, null = C19_ROWS[m.group(1)], int(m.group(2))
        ps[f"{name} NULL-{null} p_hi"], ps[f"{name} NULL-{null} p_lo"] = float(m.group(7)), float(m.group(8))
        printed[name][null] = squash(m.group(9))
        tests.append({"index": name, "null": null, "obs": float(m.group(3)), "printed": squash(m.group(9))})

    def at(changes: dict) -> dict:
        p = {**ps, **changes}
        return {name: "; ".join(f"NULL-{k} " + c19_label(p[f"{name} NULL-{k} p_hi"], p[f"{name} NULL-{k} p_lo"])
                                for k in (1, 2, 3)) for name in ("identity", "cls", "height")}
    rows_as_headline = all(r["q"].get(name) == "; ".join(f"NULL-{k} {printed[name].get(k)}" for k in (1, 2, 3))
                           for name in ("identity", "cls", "height"))
    r["info"]["tests"] = tests
    r.update(ps=ps, mc={k: C19_R for k in ps}, at=at, units={k: 5e-5 for k in ps},
             rule="r528's verdict_word on each test's two p values",
             checks=[["the nine rows carry the labels of the three headline lines", rows_as_headline]])
    return r


C20_ALPHA, C20_N, C20_EFFECT = 0.01, 20000, 0.30
# the two openers that T3's rule flags on the committed run: r522's literal verdict was written about these
C20_FLAGGED = ("A-DU", "A-TA-I-*301-WA-JA")


def read_c20(text: str) -> dict:
    """The computed tests behind r522's literal verdict: T1's result line (by rule) and the tokens that T3's rule
    flags. The verdict's prose reads the two tokens of C20_FLAGGED as openers that are not temporal; a token that
    the rule flags beyond these two is one that no prose has read ('new_flagged'). The table's rows give the p
    values of the rule."""
    problems = []
    t1 = pick(text, r"^RESULT: (ZERO LinA tokens of any LinB temporal-lexeme shape|shape hit\(s\) above)", "C20.T1",
              problems)
    head = pick(text, r"^Tokens passing the concentration test \(p<0\.01 AND obs-null>=0\.30, NOT a\s*\n"
                      r"one-token-doc artifact\):\s*\n", "C20.flagged", problems)
    q = collections.OrderedDict([("t1", None), ("new_flagged", None), ("flagged_count", None)])
    if t1:
        q["t1"] = "ZERO" if t1.group(1).startswith("ZERO") else "HITS"
    flagged = None
    if head:
        block = text[head.end():].split("\n\n", 1)[0]
        got = re.findall(r"^\s+('.*?'|\".*?\")\s+obs_frac=[0-9.]+ null=[0-9.]+ p=[0-9.]+\s*$", block, re.M)
        if got or re.search(r"^\s+\(none\)\s*$", block, re.M):
            flagged = sorted(t[1:-1] for t in got)
            q["new_flagged"] = "; ".join(t for t in flagged if t not in C20_FLAGGED) or "(none)"
            q["flagged_count"] = float(len(flagged))
        else:
            problems.append("C20.flagged: the block holds neither a token nor '(none)'")
    row = (r"^\s+('.*?'|\".*?\")\s+(\d+)\s+(\d+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+"
           r"(\[SEALING-TAG ARTIFACT\]|CONCENTRATED \(inspect interpretation\)|at/near null)\s*$")
    rows, ps, effect = [], collections.OrderedDict(), {}
    for m in re.finditer(row, text or "", re.M):
        tok, verdict = m.group(1)[1:-1], m.group(7)
        obs, null, p = float(m.group(4)), float(m.group(5)), float(m.group(6))
        rows.append({"token": tok, "n": int(m.group(2)), "slot0": int(m.group(3)), "obs_frac": obs, "null_frac": null,
                     "p": p, "verdict": verdict})
        if verdict.startswith("["):
            continue                                        # an artifact is never flagged, whatever its p
        ps[f"T3 {tok}"] = p
        diff = obs - null                                   # of two fractions printed with three decimals
        if abs(diff - C20_EFFECT) > 5e-4:                   # a printed difference of 0.299 or less, or 0.301 or more
            effect[tok] = diff >= C20_EFFECT
        else:                                               # printed as 0.300 exactly: the printed verdict tells
            effect[tok] = verdict.startswith("CONC") if p < C20_ALPHA else True
    if not rows:
        problems.append("C20: no row of T3's table")

    def at(changes: dict) -> dict:
        p = {**ps, **changes}
        fl = sorted(tok for tok in effect if effect[tok] and p[f"T3 {tok}"] < C20_ALPHA)
        return {"new_flagged": "; ".join(t for t in fl if t not in C20_FLAGGED) or "(none)",
                "flagged_count": float(len(fl))}
    by_rows = sorted(x["token"] for x in rows if x["verdict"].startswith("CONC"))
    return reading(q, info={"flagged": flagged, "t3_rows": rows}, problems=problems, ps=ps,
                   mc={k: C20_N for k in ps}, at=at, units={k: 5e-5 for k in ps},
                   rule="r522's T3 rule on each row of its table",
                   checks=[["the flagged list is the table's CONCENTRATED rows", flagged == by_rows]])


C21_ALPHA = 0.05


def c21_label(p_ex2: float, p_br: float) -> str:
    return "PARTIAL" if (p_ex2 < C21_ALPHA or p_br < C21_ALPHA) else "LARGELY NULL"


def read_c21(text: str) -> dict:
    problems = []
    v = pick(text, r"VERDICT:\s+(LARGELY\s+NULL\s+at\s+the\s+strict\s+transaction\s+level|PARTIAL\s+--)", "C21.label",
             problems)
    ex = pick(text, r"^\s*PN\+comm EXACT\s+slot-shuffle\s+(\d+)\s+([0-9.]+)\s+([0-9.]+)\s+(\S+)\s+([0-9.]+e[+-]\d+)\s",
              "C21.p_ex2", problems)
    br = pick(text, r"BRIDGING names \(appear on an ASSESSMENT tablet AND a DELIVERY tablet\):\s*\n\s*observed = (\d+)"
                    r"\s+null mean ([0-9.]+)\s+sd ([0-9.]+)\s+range \[\d+,\d+\]\s*\n\s*z = (\S+)\s+one-sided p "
                    r"\(obs >= null\) = ([0-9.]+)", "C21.p_br", problems)
    q = collections.OrderedDict([("label", None)])
    if v:
        q["label"] = "PARTIAL" if v.group(1).startswith("PARTIAL") else "LARGELY NULL"
    if not (ex and br):
        return reading(q, problems=problems)
    ps = collections.OrderedDict([("p_ex2", float(ex.group(5))), ("p_br", float(br.group(5)))])

    def at(changes: dict) -> dict:
        p = {**ps, **changes}
        return {"label": c21_label(p["p_ex2"], p["p_br"])}
    return reading(q, info={"exact_observed": int(ex.group(1)), "bridges_observed": int(br.group(1))},
                   problems=problems, ps=ps, mc={"p_ex2": 5000, "p_br": 2000}, at=at,
                   units={"p_ex2": half_unit(ex.group(5)), "p_br": half_unit(br.group(5))},
                   rule="r520's rule on p_ex2 and p_br")


def read_c24(text: str) -> dict:
    problems = []
    q, info = collections.OrderedDict(), {}
    for key, lab in (("s1", r"S1 #name-forms on >=2 arrears dossiers"),
                     ("s2", r"S2 excess arrears-dossier incidences")):
        m = pick(text, r"^\s*" + lab + r"\s+obs=\s*(\d+)\s+null=([0-9.]+)\+-([0-9.]+)\s+p\(>=obs\)=([0-9.]+)\s+"
                 r"p\(<=obs\)=([0-9.]+)", f"C24.{key}", problems)
        q[f"{key}_obs"] = float(m.group(1)) if m else None
        q[f"{key}_p"] = float(m.group(4)) if m else None
        if m:
            info[key] = {"null_mean": float(m.group(2)), "null_sd": float(m.group(3)), "p_le": float(m.group(5))}
    r = reading(q, info=info, problems=problems)
    if not problems:
        r.update(ps={k: q[k] for k in MC_CRITERION["C24"]}, mc=dict(MC_CRITERION["C24"]),
                 at=lambda changes: dict(changes), rule="the criterion with the p changed")
    return r


def read_c27(text: str) -> dict:
    problems = []
    m = pick(text, r"^U\+10744\s+(\d+)\s+(\d+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s*$", "C27.row", problems)
    j = re.search(r"^U\+10746\s+\d+\s+\d+\s+1/2\s+1/2\s+--\s+ANCHOR\s*$", text or "", re.M)
    q = collections.OrderedDict([("status", m.group(6) if m else None), ("best_value", m.group(3) if m else None)])
    info = {"relations": int(m.group(1)), "undamaged": int(m.group(2)), "margin": m.group(5),
            "editor_column_not_read": m.group(4)} if m else {}
    info["J_is_the_sources_anchor"] = bool(j)
    return reading(q, info=info, problems=problems)


def per_test(line: str) -> dict:
    return dict(x.strip().split("=", 1) for x in line.split(";") if "=" in x)


H1_LINE = r"^\s*p_rejWHO\s+= ([0-9.]+)\s+p_rejWHAT = ([0-9.]+)\s+power\(from WHAT, alpha=\.05\) = ([0-9.]+)"
C28_B = C29_B = 4000
C28_LABELS = ("MUSTER-PARADIGM CATEGORY HEAD", "RULE NOT MET")


def c28_rule(p: dict, h2_word: str) -> dict:
    """r564's adjudication rule (its lines 996, 1167, 1222, 1238, 1360-1370) on the p values of its tests: H1's two,
    H2's, H3c's, H4's, H5's. H2's verdict word is taken as printed (its p is analytic; its gate is the measure
    rate)."""
    word = {"H1": "PASS" if (p["H1"] <= 0.05 and p["H1_what"] > 0.05) else "not PASS", "H2": h2_word,
            "H4": "PASS" if p["H4"] <= 0.05 else "FAIL", "H5": "PASS" if p["H5"] <= 0.05 else "FAIL"}
    adj = bh_adjust({k: p[k] for k in ("H1", "H2", "H3c", "H4", "H5")})
    ok = {k: word[k] == "PASS" and adj[k] <= 0.05 for k in word}
    core, aux = ok["H5"] and ok["H1"], int(ok["H2"]) + int(ok["H4"])
    return {"label": C28_LABELS[0] if core and aux >= 1 else C28_LABELS[1], "ok": ok, "adjusted": adj}


def bh_rows(text: str, names: tuple, with_word: bool, what: str, problems: list):
    word = r"(PASS|FAIL|UNDERPOWERED)\s+" if with_word else r"()"
    rows = {}
    for k in names:
        m = pick(text, rf"^\s+{k}\s+([0-9.]+)\s+([0-9.]+)\s+{word}(YES|no|NO)\s*$", f"{what}.BH.{k}", problems)
        if m:
            rows[k] = {"raw_p": float(m.group(1)), "adjusted_p": float(m.group(2)), "word": m.group(3) or None,
                       "survives": m.group(4) == "YES"}
    return rows if len(rows) == len(names) else None


def read_c28(text: str) -> dict:
    problems = []
    v = pick(text, r"^VERDICT: (the \*309-family is a MUSTER-PARADIGM CATEGORY HEAD|the registered adjudication rule "
                   r"was NOT met)", "C28.label", problems)
    pt = pick(text, r"^Per-test: (.+)$", "C28.per_test", problems)
    h1 = pick(text, H1_LINE, "C28.H1", problems)
    table = bh_rows(text, ("H1", "H2", "H3c", "H4", "H5"), False, "C28", problems)
    q = collections.OrderedDict([("label", None)])
    if v:
        q["label"] = C28_LABELS[0] if "MUSTER" in v.group(1) else C28_LABELS[1]
    if problems:
        return reading(q, problems=problems)
    tests = per_test(pt.group(1))
    ps = collections.OrderedDict([("H1", table["H1"]["raw_p"]), ("H1_what", float(h1.group(2))),
                                  ("H2", table["H2"]["raw_p"]), ("H3c", table["H3c"]["raw_p"]),
                                  ("H4", table["H4"]["raw_p"]), ("H5", table["H5"]["raw_p"])])
    h2_word = tests.get("H2", "").replace("(BH-ok)", "")
    mine = c28_rule(ps, h2_word)
    checks = [["the per-test line says of H1, H2, H4 and H5 what the rule gives",
               all(mine["ok"][k] == (tests.get(k) == "PASS(BH-ok)") for k in mine["ok"])],
              ["the BH table's adjusted p values are those of its raw p values",
               all(abs(mine["adjusted"][k] - table[k]["adjusted_p"]) <= 3.5e-5 for k in table)],
              ["H1's raw p is p_rejWHO", abs(ps["H1"] - float(h1.group(1))) <= 5.5e-5]]
    return reading(q, info={"per_test": tests, "bh": table, "power_h1": float(h1.group(3))}, ps=ps,
                   mc={k: C28_B for k in ("H1", "H1_what", "H3c", "H4", "H5")},
                   at=lambda changes: {"label": c28_rule({**ps, **changes}, h2_word)["label"]},
                   units={"H1": 5e-6, "H1_what": 5e-5, "H2": 5e-6, "H3c": 5e-6, "H4": 5e-6, "H5": 5e-6},
                   rule="r564's rule on the p values of its five tests", checks=checks)


C29_LABELS = {"the *815-family is a QUANTIFIED VESSEL-IDEOGRAM-CLASS HEAD": "QUANTIFIED VESSEL-IDEOGRAM-CLASS HEAD",
              "vessel-ideogram-class, pictorial anchor (r505-inherited)": "PICTORIAL ANCHOR ONLY",
              "the registered adjudication rule was NOT met": "RULE NOT MET"}


def c29_rule(p: dict, a1: bool, a2: bool, dir_high: bool, k_frac: int) -> dict:
    """r565's adjudication rule (its lines 1198, 1322, 1421, 1556, 1565-1569, 1597) on the p values of its tests
    (H1's two, H2's, H3's, H3c's, H4's), the anchors A1 and A2, H3's direction and the family's fraction count."""
    h3_word = "PASS" if (p["H3"] <= 0.05 and dir_high) else "FAIL"
    adj = bh_adjust({k: p[k] for k in ("H1", "H2", "H3", "H3c", "H4")})
    cond_i = a1 and a2
    cond_ii = h3_word == "PASS" and adj["H3"] <= 0.05
    cond_iii = (not (p["H1_what"] <= 0.05 and p["H1"] > 0.05)) and k_frac == 0
    label = ("QUANTIFIED VESSEL-IDEOGRAM-CLASS HEAD" if (cond_i and cond_ii and cond_iii)
             else "PICTORIAL ANCHOR ONLY" if (cond_i and cond_iii) else "RULE NOT MET")
    return {"label": label, "h3_after_bh": cond_ii, "adjusted": adj}


def read_c29(text: str) -> dict:
    problems = []
    v = pick(text, r"^VERDICT: (the \*815-family is a QUANTIFIED VESSEL-IDEOGRAM-CLASS HEAD|vessel-ideogram-class, "
                   r"pictorial anchor \(r505-inherited\)|the registered adjudication rule was NOT met)", "C29.label",
             problems)
    an = pick(text, r"^Anchors: (.+)$", "C29.anchors", problems)
    pt = pick(text, r"^Per-test: (.+)$", "C29.per_test", problems)
    h1 = pick(text, H1_LINE, "C29.H1", problems)
    hi = pick(text, r"^\s*HIGH = (True|False) ; two-sided perm p = ([0-9.]+)\s*$", "C29.H3_direction", problems)
    kf = pick(text, r"^\s*family: k=(\d+) fractions on n=(\d+) quantified rows", "C29.fractions", problems)
    table = bh_rows(text, ("H1", "H2", "H3", "H3c", "H4"), True, "C29", problems)
    q = collections.OrderedDict([("label", C29_LABELS[v.group(1)] if v else None)])
    if problems:
        return reading(q, problems=problems)
    tests, anchors = per_test(pt.group(1)), per_test(an.group(1))
    a1, a2 = anchors.get("A1") == "CONFIRMED", anchors.get("A2") == "CONFIRMED"
    dir_high, k_frac = hi.group(1) == "True", int(kf.group(1))
    ps = collections.OrderedDict([("H1", table["H1"]["raw_p"]), ("H1_what", float(h1.group(2))),
                                  ("H2", table["H2"]["raw_p"]), ("H3", table["H3"]["raw_p"]),
                                  ("H3c", table["H3c"]["raw_p"]), ("H4", table["H4"]["raw_p"])])
    mine = c29_rule(ps, a1, a2, dir_high, k_frac)
    checks = [["the per-test line says of H3 what the rule gives",
               mine["h3_after_bh"] == (tests.get("H3") == "PASS(BH-ok)")],
              ["the BH table's adjusted p values are those of its raw p values",
               all(abs(mine["adjusted"][k] - table[k]["adjusted_p"]) <= 3.5e-5 for k in table)],
              ["H1's raw p is p_rejWHO", abs(ps["H1"] - float(h1.group(1))) <= 5.5e-5],
              ["H3's raw p is the permutation p of its line", abs(ps["H3"] - float(hi.group(2))) <= 5.5e-5]]
    return reading(q, info={"anchors": anchors, "per_test": tests, "bh": table, "h3_direction_high": dir_high,
                            "fractions": k_frac, "quantified_rows": int(kf.group(2))}, ps=ps,
                   mc={k: C29_B for k in ("H1", "H1_what", "H3", "H3c")},
                   at=lambda changes: {"label": c29_rule({**ps, **changes}, a1, a2, dir_high, k_frac)["label"]},
                   units={"H1": 5e-6, "H1_what": 5e-5, "H2": 5e-6, "H3": 5e-6, "H3c": 5e-6, "H4": 5e-6},
                   rule="r565's rule on the p values of its tests, the anchors, H3's direction and the fraction count",
                   checks=checks)


C30_TAGS = (("KU", "H3"), ("KA", "H4"), ("RO", "H5"), ("ZE", "H6"))
C30_ALPHA, C30_B = 0.05, 2000


def c30_label(p: float) -> str:
    return "PASS(non-person volume)" if p <= C30_ALPHA else "FAIL"


def read_c30(text: str) -> dict:
    problems, q, ps = [], collections.OrderedDict(), collections.OrderedDict()
    for tag, h in C30_TAGS:
        m = pick(text, rf"VERDICT {h} \({tag}\): (PASS\(non-person volume\)|FAIL) \(p=([0-9.]+) at m=1\)\s*$",
                 f"C30.{tag}", problems)
        q[tag] = m.group(1) if m else None
        if m:
            ps[tag] = float(m.group(2))
    if problems:
        return reading(q, problems=problems)
    return reading(q, ps=ps, mc={k: C30_B for k in ps}, units={k: 5e-5 for k in ps},
                   at=lambda changes: {tag: c30_label({**ps, **changes}[tag]) for tag in ps},
                   rule="r567's rule on each tag's raw p at m = 1")


READERS = {
    "C02": read_c02, "C26": read_c26, "C12": read_c12, "C13": read_c13, "C14": read_c14, "C17": read_c17,
    "C19": read_c19, "C20": read_c20, "C21": read_c21, "C24": read_c24, "C27": read_c27, "C28": read_c28,
    "C29": read_c29, "C30": read_c30,
}
for _cid in ("C05", "C06", "C07", "C08", "C09"):
    READERS[_cid] = (lambda text, c=_cid: read_r489(c, text))
for _cid in ("C10", "C11"):
    READERS[_cid] = (lambda text, c=_cid: read_coverage(c, text))
for _cid in ("C01", "C03", "C04", "C15", "C18", "C22", "C23", "C25"):
    READERS[_cid] = (lambda text, c=_cid: read_as_r712(c, text))
LABELS = {      # the quantities of a claim that are labels (compared for equality); the others are numbers
    "C05": ("verdict",), "C06": ("verdict",), "C07": ("verdict",), "C08": ("verdict",), "C09": ("verdict",),
    "C19": ("identity", "cls", "height"), "C21": ("label",), "C22": ("H1", "H2", "H3", "H4"),
    "C27": ("status", "best_value"), "C28": ("label",), "C29": ("label",), "C30": ("KU", "KA", "RO", "ZE"),
}
STRINGS = {"C20": ("t1", "new_flagged")}     # quantities that are strings and enter the criterion (not labels)


def criterion_of(cid: str) -> str:
    return CRITERION.get(cid, claim_of(cid)["criterion"] if cid != "C16" else "True")


def tolerance_of(cid: str, name: str):
    if name in TOLERANCE.get(cid, {}):
        return TOLERANCE[cid][name]
    spec = claim_of(cid)["q"].get(name)
    return spec[2] if spec else None


def read_claim(cid: str, text: str) -> dict:
    return READERS[cid](text)


# ---------------------------------------------------------------------------------------------------- evaluation
def same(a, b) -> bool:
    if isinstance(a, float) and isinstance(b, float):
        return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)
    return a == b


def holds(cid: str, q: dict) -> bool:
    env = {"__builtins__": {}, "abs": abs, "min": min, "max": max}
    return bool(eval(criterion_of(cid), env, dict(q)))  # noqa: S307 -- the registered expressions


def met(cid: str, q: dict, committed_q: dict) -> bool:
    """Whether the claim is met by these quantities: its criterion holds and its labels are the committed ones."""
    return holds(cid, q) and all(q[k] == committed_q[k] for k in LABELS.get(cid, ()))


def matters(r: dict) -> list:
    """The Monte Carlo p values of a claim that are tried together (rule 6): all of them where the claim has at most
    JOINT_ALL; otherwise those whose replacement by one of the two ends of its interval changes a quantity of the
    claim, the other p values standing as printed or one other p that matters standing at one of its ends (repeated
    until no further p is found)."""
    names = list(r["mc"])
    if len(names) <= JOINT_ALL:
        return names
    ends = {k: wilson(r["ps"][k], r["mc"][k]) for k in names}
    found, states = [], [{}]
    while True:
        new = [k for k in names if k not in found
               and any(q_at(r, {**s, k: v}) != q_at(r, s) for s in states for v in ends[k])]
        if not new:
            return found
        found += new
        states = [{}] + [{k: v} for k in found for v in ends[k]]


def trials(cid: str, r: dict, committed_q: dict) -> dict:
    """Rule 6. Every Monte Carlo p that matters (matters()) at the lower end of its Wilson interval, as printed and at
    the upper end, in every combination, the rule and the criterion applied again each time: in how many of the
    combinations the claim is met. The claim is on the line if it is met in one combination and not in another, and,
    uncounted, if more than JOINT_CAP p values matter. Beside it, each Monte Carlo p alone."""
    singles = []
    for name, n in r["mc"].items():
        p = r["ps"][name]
        lo, hi = wilson(p, n)
        singles.append({"name": name, "p": p, "replicates": n, "interval": [lo, hi],
                        "met_at_low_printed_high": [met(cid, q_at(r, {name: v}), committed_q) for v in (lo, p, hi)]})
    tried = matters(r)
    joint = {"tried": tried, "combinations": 0, "met": 0, "uncounted": len(tried) > JOINT_CAP}
    if not joint["uncounted"]:
        values = []
        for k in tried:
            lo, hi = wilson(r["ps"][k], r["mc"][k])
            values.append((lo, r["ps"][k], hi))
        for combo in itertools.product(*values):
            joint["combinations"] += 1
            joint["met"] += int(met(cid, q_at(r, dict(zip(tried, combo))), committed_q))
    on_line = joint["uncounted"] or 0 < joint["met"] < joint["combinations"]
    return {"singles": singles, "joint": joint, "on_the_line": on_line}


def not_reproduced(cid: str, committed: dict, base: dict) -> list:
    """The quantities, the rule's p values and the other things read that the baseline rerun does not give as the
    committed file has them."""
    out = [k for k in committed["q"] if not same(committed["q"][k], base["q"].get(k))]
    for k, v in committed["ps"].items():
        b, n = base["ps"].get(k), MC_REPRODUCTION.get((cid, k))
        if n and isinstance(b, float):
            if abs(v - b) > 3.0 * math.sqrt(2.0 * v * (1.0 - v) / n) + 5e-4:
                out.append(k)
        elif not same(v, b):
            out.append(k)
    for k, v in committed["info"].items():
        if json.dumps(v, sort_keys=True) != json.dumps(base["info"].get(k), sort_keys=True):
            out.append(k)
    return out


def evaluate(cid: str, committed: dict, base: dict, cur: dict, run_error: str = None) -> dict:
    """A claim's status on the current corpus, by the registered rule, from its three readings."""
    if committed["problems"]:
        raise SystemExit(f"{cid}: the committed results file cannot be read as registered: {committed['problems']}")
    row = {"id": cid, "claim": claim_of(cid)["claim"], "source": claim_of(cid)["source"], "reading": READING[cid],
           "note": NOTES.get(cid, ""), "criterion": criterion_of(cid), "committed": committed["q"],
           "baseline_rerun": base["q"] if base else None, "current": cur["q"] if cur else None,
           "ps": {"committed": committed["ps"], "baseline_rerun": base["ps"] if base else None,
                  "current": cur["ps"] if cur else None},
           "info": cur["info"] if cur else {}, "info_committed": committed["info"],
           "rule": committed["rule"], "checks": cur["checks"] if cur else [],
           "problems": list(cur["problems"]) if cur else [],
           "lines": [], "joint": None, "moved": [], "labels_changed": [], "responded": {}, "why": ""}
    if base is None or base["problems"]:
        row.update(status="NOT_REPRODUCED", why="the baseline run failed or cannot be read: "
                                               + "; ".join((base or {}).get("problems", []) or ["no run"]))
        return row
    diff = not_reproduced(cid, committed, base)
    if diff:
        row.update(status="NOT_REPRODUCED", why=f"the baseline rerun differs on {diff}")
        return row
    if cur is None or cur["problems"] or any(v is None for v in cur["q"].values()):
        why = (f"the source's run failed: {last_line(run_error)}" if run_error else
               "the source's run left no results text" if cur is None else
               "; ".join(cur["problems"]) or "a registered quantity is missing")
        row.update(status="NOT_COMPUTABLE", why=why)
        return row
    no_p = [k for k in cur["mc"] if not 0.0 <= cur["ps"][k] <= 1.0]
    if no_p:
        row.update(status="NOT_COMPUTABLE", why=f"a Monte Carlo p is read that does not lie between 0 and 1: {no_p}")
        return row
    if not rule_consistent(cur):
        bad = [what for what, ok in cur["checks"] if not ok] or [cur["rule"]]
        row.update(status="NOT_COMPUTABLE", why=f"the rule applied again does not give what is printed: {bad}")
        return row
    q = cur["q"]
    tried = trials(cid, cur, committed["q"])
    row["lines"], row["joint"] = tried["singles"], tried["joint"]
    labels = LABELS.get(cid, ())
    row["labels_changed"] = [k for k in labels if q[k] != committed["q"][k]]
    row["moved"] = [k for k in q if k not in labels and k not in STRINGS.get(cid, ())
                    and tolerance_of(cid, k) is not None and abs(q[k] - committed["q"][k]) > tolerance_of(cid, k)]
    row["responded"] = {k: not same(q[k], committed["q"][k]) for k in q}
    if tried["on_the_line"]:
        j = tried["joint"]
        row.update(status="ON_THE_LINE", why=(
            f"more than {JOINT_CAP} Monte Carlo p values lie at their lines: {j['tried']}" if j["uncounted"] else
            f"met in {j['met']} of the {j['combinations']} combinations of {j['tried']} (each at the lower end of "
            f"its interval, as printed, or at the upper end)"))
    elif not met(cid, q, committed["q"]):
        if not holds(cid, q) and cid in UNMET_IS:
            row.update(status=UNMET_IS[cid][0], why=UNMET_IS[cid][1])
        else:
            row.update(status="FAILS", why="; ".join(x for x in (
                "" if holds(cid, q) else "criterion not met",
                f"labels changed: {row['labels_changed']}" if row["labels_changed"] else "") if x))
    elif row["moved"]:
        row.update(status="HOLDS_MOVED", why=f"moved beyond tolerance: {row['moved']}")
    else:
        row["status"] = "HOLDS"
    return row


def verdict_of(statuses: list) -> str:
    if "FAILS" in statuses:
        return "SYNOPSIS_REVISED"
    if any(s in UNVERIFIED for s in statuses):
        return "SYNOPSIS_UNVERIFIED_IN_PART"
    return "SYNOPSIS_HOLDS"


# ------------------------------------------------------------------------- the notation words (C10, C11, C13)
def notation_side(tag: str, corpus: Path) -> dict:
    """From R742's capture of R572's run on a corpus (the capture, the recipe and the notation rule as R742 has
    them): C13 with the notation rule (the core's words with a lost sign written '[?]' set aside from the residue
    and from everything written), and the notation words among all the lexical slots, as tokens and as types, with
    the capture's own universe."""
    m742 = _load("r742_for_r745", R742_SCRIPT)
    cap = m742.capture(m742.S572, corpus, tag)
    rec = m742.recipe(cap)
    both = rec["without_notation_both"]
    words = [s for s in cap["slots"] if m742.is_notation_word(s["raw"])]
    tiers = collections.Counter({s["type"]: s["tier"] for s in words}.values())
    return {
        "c13": {"q": collections.OrderedDict([("residue", float(both["residue"])),
                                              ("residue_pct", 100.0 * both["residue"] / both["everything_written"])]),
                "notation_words": rec["notation_words"], "everything_written": both["everything_written"],
                "numerator_only_pct": 100.0 * rec["without_notation_numerator"]["residue"] / rec["everything_written"],
                "legacy_by_the_capture": {"residue": rec["residue"], "everything_written": rec["everything_written"],
                                          "core_tokens": rec["core_tokens"], "oo_moved": rec["oo_moved"]}},
        "words": {"tokens": len(words), "types": len({s["type"] for s in words}),
                  "universe_tokens": len(cap["slots"]), "universe_types": len({s["type"] for s in cap["slots"]}),
                  "tiers_of_the_types_in_the_capture": dict(sorted(tiers.items()))}}


def c13_status(legacy_row: dict, notation: dict, committed_q: dict) -> dict:
    """The status of C13 from its two readings: the legacy reader's row (evaluated as any claim) and the notation
    rule's values under the same criterion and tolerances. Where one fails and the other does not,
    TURNS_ON_NOTATION; otherwise the legacy reader's status."""
    if legacy_row["status"] in ("NOT_REPRODUCED", "NOT_COMPUTABLE"):
        return {"status": legacy_row["status"], "why": legacy_row["why"]}
    info = legacy_row["info"]
    if (notation["legacy_by_the_capture"]["residue"] != legacy_row["current"]["residue"]
            or notation["legacy_by_the_capture"]["everything_written"] != info["everything_written"]):
        return {"status": "NOT_COMPUTABLE", "why": "the capture of R572's run and its results text do not give the "
                                                   "same legacy residue"}
    nq = notation["q"]
    n_moved = [k for k in nq if abs(nq[k] - committed_q[k]) > tolerance_of("C13", k)]
    n_status = "FAILS" if not holds("C13", nq) else ("HOLDS_MOVED" if n_moved else "HOLDS")
    l_status = legacy_row["status"]
    if (l_status == "FAILS") != (n_status == "FAILS"):
        return {"status": "TURNS_ON_NOTATION", "legacy_status": l_status, "notation_status": n_status,
                "why": f"the legacy reader gives {l_status}, the notation rule {n_status}"}
    return {"status": l_status, "legacy_status": l_status, "notation_status": n_status, "why": legacy_row["why"]}


def notation_corners(cid: str, counts: dict, n: int) -> dict:
    """Two corners of a reading of C10 or C11 that sets n notation words (types for C10, tokens for C11) aside from
    the universe, R572's tier of each after its v3 moves being unknown. 'worst' takes them out of FUNCTION (what
    does not fit there, out of OPAQUE, then READ): the lowest FUNCTION share with the highest READ share. 'best'
    takes them out of READ (then OPAQUE, then FUNCTION): the lowest READ share with the highest FUNCTION share. A
    criterion that asks for a READ share below a line and a FUNCTION share above one is met under every assignment
    of tiers if it is met at 'worst', and under none if it is not met at 'best'."""
    r, f, o = counts["read"], counts["function"], counts["opaque"]
    total = "types" if cid == "C10" else "tokens"

    def shares(r2: int, f2: int, o2: int):
        t = r2 + f2 + o2
        if min(r2, f2, o2) < 0 or t <= 0:
            return None
        return collections.OrderedDict([(total, float(t)), ("read", 100.0 * r2 / t), ("func", 100.0 * f2 / t),
                                        ("opaque", 100.0 * o2 / t)])
    from_f = min(n, f)
    from_o = min(n - from_f, o)
    worst = shares(r - (n - from_f - from_o), f - from_f, o - from_o)
    from_r = min(n, r)
    from_o = min(n - from_r, o)
    best = shares(r - from_r, f - (n - from_r - from_o), o - from_o)
    return {"set_aside": n, "worst": worst, "best": best}


def notation_status(cid: str, legacy_row: dict, corners: dict) -> dict:
    """The status of C10 or C11 with the notation words' part bounded: the legacy reader's status if the criterion
    is met at the worst corner (the legacy reader meeting it) or not met at the best one (the legacy reader failing
    it); TURNS_ON_NOTATION otherwise."""
    legacy = legacy_row["status"]
    if legacy in ("NOT_REPRODUCED", "NOT_COMPUTABLE"):
        return {"status": legacy, "why": legacy_row["why"]}
    if corners["worst"] is None or corners["best"] is None:
        return {"status": "NOT_COMPUTABLE", "why": "the capture counts as many notation words as the universe "
                                                   "holds, or more: there is no reading"}
    worst = holds(cid, corners["worst"])
    best = holds(cid, corners["best"])
    out = {"met_at_the_worst_corner": worst, "met_at_the_best_corner": best}
    if (legacy != "FAILS" and worst) or (legacy == "FAILS" and not best):
        return {"status": legacy, "why": legacy_row["why"], **out}
    return {"status": "TURNS_ON_NOTATION", **out,
            "why": f"the legacy reader gives {legacy}; with the notation words set aside the criterion is "
                   f"{'met' if worst else 'not met'} at the least favourable assignment of their tiers and "
                   f"{'met' if best else 'not met'} at the most favourable"}


def with_notation(cid: str, row: dict, committed_q: dict, base: dict, cur: dict) -> dict:
    """C10, C11, C13: the row with the notation's reading beside the legacy reader's, and the status that the two
    give. base, cur: the sides (side()) of the baseline and of the corpus under test."""
    row = dict(row)
    row["legacy_status"] = row["status"]
    nb, nc = base["notation"], cur["notation"]
    part = "c13" if cid == "C13" else "words"
    row["notation"] = {"baseline": nb[part] if nb else None, "current": dict(nc[part]) if nc else None}
    if nb is None:
        row.update(status="NOT_REPRODUCED", why=f"R742's capture of R572's run on the baseline failed: "
                                                f"{base['notation_error']}")
        return row
    if cid == "C13":
        as_committed = nb["c13"]["notation_words"] == 0 and all(
            same(nb["c13"]["q"][k], committed_q[k]) for k in nb["c13"]["q"])
    else:
        unit = "types" if cid == "C10" else "tokens"
        as_committed = nb["words"][unit] == 0 and nb["words"][f"universe_{unit}"] == committed_q[unit]
    if not as_committed:
        row.update(status="NOT_REPRODUCED", why="the notation's reading of the baseline is not the committed one "
                                                "(the baseline has no notation word)")
        return row
    if row["status"] in ("NOT_REPRODUCED", "NOT_COMPUTABLE"):
        return row
    if nc is None:
        row.update(status="NOT_COMPUTABLE", why=f"R742's capture of R572's run failed: {cur['notation_error']}")
        return row
    if cid == "C13":
        row.update(c13_status(row, nc["c13"], committed_q))
        return row
    unit = "types" if cid == "C10" else "tokens"
    if nc["words"][f"universe_{unit}"] != row["current"][unit]:
        row.update(status="NOT_COMPUTABLE", why=f"the capture of R572's run and its results text do not give the "
                                                f"same number of {unit}")
        return row
    corners = notation_corners(cid, row["info"]["counts"], nc["words"][unit])
    row["notation"]["current"]["corners"] = corners
    row.update(notation_status(cid, row, corners))
    return row


# ----------------------------------------------------------------------------------------------- C22: parser L
def calls_at(m733, test: str, res: dict, width: float) -> list:
    """R733's calls() with the width of its band set to `width` standard errors for this one call (R733's own
    width, SE_WIDTH, is put back): the labels that R525's rule gives over the p, and for H1, H2 and H4 over the
    effect as well, plus and minus that many standard errors."""
    keep = m733.SE_WIDTH
    m733.SE_WIDTH = width
    try:
        return m733.calls(test, res)
    finally:
        m733.SE_WIDTH = keep


def c22_under_l(tag: str, corpus: Path) -> dict:
    """R525's four labelled tests on a corpus under R733's parser L, as R733's registered run decided them: R733's
    pools and engine, for each test a fresh stream of R733's registered number of shuffles (FRESH['nperm']) from
    its registered seed, R733's label rule. A test's calls are the labels over this round's band (BAND_Z standard
    errors; R733's own width is two, and the calls at two are kept beside). C22's status is R733's rule over every
    combination of the calls."""
    m733 = _load("r733_for_r745", R733_SCRIPT)
    data = json.loads(Path(corpus).read_text(encoding="utf-8"))
    sha = sha256(corpus)
    name = f"r745_{tag}"
    m733.guard_data(name, sha)
    mod = m733.load_r525(C22_PARSER)
    pools = m733.pools_of(mod, name, data)
    out, n = {}, m733.FRESH["nperm"]
    for t in m733.LABELLED:
        seed = m733.FRESH["seeds"][t]
        key = hashlib.sha256(f"{text_sha(R733_SCRIPT)}|{m733.CODE['r525']['sha256']}|{sha}|{C22_PARSER}|{t}|{seed}|"
                             f"{n}".encode()).hexdigest()[:16]
        path = RUNS_DIR / f"c22_parser_{C22_PARSER.lower()}" / f"{t}_{n}_{key}.json"
        if not path.exists():
            res = m733.run_test(mod, t, pools, random.Random(seed), n)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(res) + "\n", encoding="utf-8", newline="\n")
        res = json.loads(path.read_text(encoding="utf-8"))
        out[t] = {**res, "nperm": n, "seed": seed, "label": m733.label_of(t, res), "branch": m733.branch(t, res),
                  "calls": calls_at(m733, t, res, BAND_Z), "calls_at_r733s_width": m733.calls(t, res)}
    status = m733.decided(m733.c22_statuses({t: out[t]["calls"] for t in m733.COMMITTED_LABELS}))
    return {"parser": C22_PARSER, "corpus_sha256": sha, "shuffles": n, "band_se": BAND_Z,
            "r733s_band_se": m733.SE_WIDTH, "tests": out, "status_by_r733s_rule": status,
            "units": {t: len(pools[t]) for t in m733.LABELLED}, "committed_labels": dict(m733.COMMITTED_LABELS)}


def c22_row(legacy: dict, under_l_base: dict, under_l_cur: dict, error: str = None) -> dict:
    """C22's row: decided under parser L; R525's own parser (the legacy row, as any claim) beside it."""
    row = dict(legacy)
    row["legacy_status"] = legacy["status"]
    row["under_L"] = {"baseline": under_l_base, "current": under_l_cur}
    if under_l_base is None or under_l_base["status_by_r733s_rule"] != "HOLDS":
        row.update(status="NOT_REPRODUCED", why="under parser L the baseline does not give R525's committed labels")
    elif legacy["status"] == "NOT_REPRODUCED":
        pass
    elif under_l_cur is None:
        row.update(status="NOT_COMPUTABLE", why="R525 under parser L could not be run: " + (error or "no run"))
    else:
        s = under_l_cur["status_by_r733s_rule"]
        labels = {t: under_l_cur["tests"][t]["label"] for t in under_l_cur["tests"]}
        row.update(status={"HOLDS": "HOLDS", "FAILS": "FAILS", "UNDECIDED": "ON_THE_LINE"}[s],
                   why=f"under parser L: {labels}; R525's own parser: {legacy['status']}")
    return row


# ------------------------------------------------------------------------------------------------------- C16
def c16_row(report: dict) -> dict:
    """C16 from R744's registered verdict, by the mapping that this round registers."""
    c = claim_of("C16")
    return {"id": "C16", "claim": c["claim"], "source": "r744_commodity_mix_by_date (R458 is not read)",
            "reading": READING["C16"], "note": NOTES["C16"], "criterion": "R744's verdict is FLAT_WITHIN_POWER",
            "committed": {}, "baseline_rerun": None,
            "current": {"r744_verdict": report["verdict"], "p": report["test"]["p"],
                        "robust": report["leave_one_out"]["robust"],
                        "power_at_f1": report["positive_control"]["power_at_f1"]},
            "ps": {}, "info": {"r744_reading": report["reading"],
                               "r744_layer_sha256": report["inputs"]["layer_sha256"]},
            "info_committed": {}, "rule": "", "checks": [], "problems": [], "lines": [], "joint": None, "moved": [],
            "labels_changed": [], "responded": {}, "status": R744_TO_C16[report["verdict"]],
            "why": f"R744's registered verdict is {report['verdict']}"}


# ------------------------------------------------------------------------------------------------------ the gates
def check_source_lines() -> list:
    bad = []
    for stem, lines in SOURCE_LINES.items():
        have = (ROOT / "analysis" / f"{stem}.py").read_text(encoding="utf-8").splitlines()
        for n, want in lines.items():
            got = have[n - 1].strip() if n <= len(have) else None
            if got != want:
                bad.append(f"{stem}:{n}: {got!r}, registered {want!r}")
    return bad


def committed_text(source: str) -> str:
    return (ROOT / "analysis" / f"{source}_results.txt").read_text(encoding="utf-8", errors="replace")


def committed_readings() -> dict:
    out = {}
    for cid in CLAIM_IDS:
        if cid != "C16":
            out[cid] = read_claim(cid, committed_text(claim_of(cid)["source"]))
    return out


def controls() -> dict:
    """R712's table of the synopsis's null claims and their positive controls: for each null claim among the thirty,
    the control status of its source round (read, not rerun)."""
    with open(R712_CONTROLS, encoding="utf-8", newline="") as fh:
        table = list(csv.DictReader(fh, delimiter="\t"))
    out = {}
    for cid, start in CONTROL_OF.items():
        hit = [r for r in table if r["claim"].startswith(start)]
        if len(hit) != 1:
            raise SystemExit(f"{cid}: {len(hit)} rows of R712's table of null claims begin with {start!r}")
        if claim_of(cid)["source"] not in hit[0]["source_rounds"]:
            raise SystemExit(f"{cid}: the row of R712's table that begins with {start!r} does not name its source")
        out[cid] = {"status": hit[0]["control_status"], "claim_in_r712s_table": hit[0]["claim"]}
    return out


def registered_table(committed: dict = None) -> list:
    """The registration's table, from this script's constants and its reading of the committed results files: per
    claim its criterion, its quantities (each with its tolerance, or 'label', 'text' or 'derived'), what an unmet
    criterion gives, and how many Monte Carlo p values are tried (with the source's number of replicates)."""
    committed = committed or committed_readings()
    lines = []
    for cid in CLAIM_IDS:
        if cid == "C16":
            lines.append("C16 | R744's verdict: " + "; ".join(f"{k} -> {v}" for k, v in R744_TO_C16.items()))
            continue
        r = committed[cid]
        kinds = []
        for k in r["q"]:
            tol = tolerance_of(cid, k)
            kinds.append(f"{k} (" + ("label" if k in LABELS.get(cid, ()) else "text" if k in STRINGS.get(cid, ())
                                     else "derived" if tol is None else f"tolerance {tol:g}") + ")")
        reps = collections.Counter(r["mc"].values())
        mc = "; ".join(f"{n} of {rep} replicates" for rep, n in sorted(reps.items())) or "none"
        bounded = " | the notation words' part is bounded: TURNS_ON_NOTATION unless the corners agree with this"
        more = {"C10": bounded, "C11": bounded,
                "C13": " | a second reading, by the notation rule: TURNS_ON_NOTATION where one fails and one does not",
                "C22": " | this is R525's own parser, kept beside; the status is R733's rule under parser L"
                }.get(cid, "")
        lines.append(f"{cid} | {criterion_of(cid)} | {', '.join(kinds)} | unmet: {UNMET_IS.get(cid, ('FAILS',))[0]} | "
                     f"Monte Carlo p values tried: {mc}{more}")
    return lines


def check_pins(registered: bool) -> None:
    m = r712()
    if sha256(m.BASELINE) != BASELINE_SHA256:
        raise SystemExit("the baseline is not the pinned file")
    checks = {"r712_script": lambda: text_sha(R712_SCRIPT), "r733_script": lambda: text_sha(R733_SCRIPT),
              "r742_script": lambda: text_sha(R742_SCRIPT), "sources": lambda: fingerprint(source_scripts()),
              "committed_results": lambda: fingerprint(committed_results()),
              "support": lambda: fingerprint(support_files()),
              "r712_report": lambda: text_sha(R712_REPORT), "r712_null_controls": lambda: text_sha(R712_CONTROLS),
              "r744_report": lambda: text_sha(R744_REPORT)}
    for name, fn in checks.items():
        if PINS[name] and fn() != PINS[name]:
            raise SystemExit(f"{name} is not the pinned text")
    if registered:
        if not all(PINS.values()):
            raise SystemExit("a pin is empty: the design is not registered, and the registered run does not start")
        if text_sha(REGISTRATION) != PINS["registration"]:
            raise SystemExit("the registration is not the pinned text: the registered run does not start")
        if sha256(current_corpus()) != CURRENT_SHA256:
            raise SystemExit("the current corpus is not the layer that the design was registered on")


def check_reports(r744: dict, old: dict) -> None:
    """R744's report and R712's are of the layer that this round reads."""
    if r744["inputs"]["layer_sha256"] != CURRENT_SHA256:
        raise SystemExit("R744's report is of another layer than the current corpus")
    if old["current_sha256"] != CURRENT_SHA256:
        raise SystemExit("R712's committed report is of another layer than the current corpus")


def check_committed(committed: dict) -> None:
    """The committed results files give every registered quantity, the rule applied again gives what they print,
    T3 flags the two registered openers, and every claim is met clear of its lines."""
    unreadable = {cid: r["problems"] or [what for what, ok in r["checks"] if not ok] or "a quantity or the rule"
                  for cid, r in committed.items()
                  if r["problems"] or any(v is None for v in r["q"].values()) or not rule_consistent(r)}
    if unreadable:
        raise SystemExit(f"the committed results files cannot be read as registered: {unreadable}")
    if tuple(committed["C20"]["info"]["flagged"]) != C20_FLAGGED:
        raise SystemExit("the tokens that r522's T3 flags on the committed run are not the two registered openers")
    for cid, r in committed.items():
        if not met(cid, r["q"], r["q"]) or trials(cid, r, r["q"])["on_the_line"]:
            raise SystemExit(f"{cid}: the committed run does not meet the registered criterion clear of its lines")


def gates(registered: bool) -> dict:
    check_pins(registered)
    bad = check_source_lines()
    if bad:
        raise SystemExit("a cited source line is not as registered:\n  " + "\n  ".join(bad))
    controls()
    committed = committed_readings()
    check_committed(committed)
    return committed


# -------------------------------------------------------------------------------------------------------- the run
def run_sources(tag: str, corpus: Path) -> dict:
    """Every source round on a corpus, through R712's sandbox and run cache: {source: {'text', 'error'}}."""
    m = r712()
    runs = m.run_batch([(s, tag, corpus, {}) for s in sources()])
    out = {}
    for s in sources():
        run = runs[(s, tag)]
        out[s] = {"text": m.results_text(run, s) if not run.get("error") else None,
                  "error": plain(m.rel_error(run.get("error"))[-300:]) if run.get("error") else None,
                  "reads": run.get("reads", []), "written": sorted(run.get("written", {}))}
    check_independent(out)
    return out


def check_independent(runs: dict) -> None:
    """No source reads what another source wrote in its run (R712 chains such runs; this round does not)."""
    written = {rel: s for s in runs for rel in runs[s]["written"]}
    for s in runs:
        deps = sorted({written[r] for r in runs[s]["reads"] if r in written and written[r] != s})
        if deps:
            raise SystemExit(f"{s} reads the output of {deps}: R712's chained runs are not provided for here")


def side(tag: str, corpus: Path, strict: bool) -> dict:
    """What is computed on one corpus: the sources' runs, R742's capture for the notation (C10, C11, C13) and R525
    under parser L (C22). On the baseline (strict) an error in the last two stops the run; on the corpus under test
    it is recorded, and the claims that need the part are NOT_COMPUTABLE."""
    out = {"runs": run_sources(tag, corpus), "notation": None, "notation_error": None, "under_l": None,
           "under_l_error": None}
    for key, fn in (("notation", notation_side), ("under_l", c22_under_l)):
        try:
            out[key] = fn(tag, corpus)
        except (Exception, SystemExit) as exc:  # noqa: BLE001 -- recorded, see the docstring
            if strict:
                raise
            out[f"{key}_error"] = brief(f"{type(exc).__name__}: {exc}")
    return out


def safe_read(cid: str, text: str) -> dict:
    """A claim's reading of a results text; a reader that stops on a text gives a reading with a problem."""
    try:
        return read_claim(cid, text)
    except Exception as exc:  # noqa: BLE001 -- a text that a reader cannot take is a text without the quantity
        why = brief(f"{type(exc).__name__}: {exc}", 200)
        return reading(collections.OrderedDict(), problems=[f"{cid}: the reader stopped ({why})"])


def claim_row(cid: str, committed: dict, base: dict, cur: dict, control: dict) -> dict:
    """One claim's row: its three readings evaluated, with the notation's reading (C10, C11, C13), parser L (C22)
    and the source round's control status (the null claims)."""
    src = claim_of(cid)["source"]
    b, c = base["runs"][src], cur["runs"][src]
    row = evaluate(cid, committed[cid], safe_read(cid, b["text"]) if b["text"] is not None else None,
                   safe_read(cid, c["text"]) if c["text"] is not None else None, run_error=c["error"])
    if cid in ("C10", "C11", "C13"):
        row = with_notation(cid, row, committed[cid]["q"], base, cur)
    if cid == "C22":
        row = c22_row(row, base["under_l"], cur["under_l"], cur["under_l_error"])
    if cid in control:
        row["control"] = control[cid]
    return row


def stopped_row(cid: str, committed: dict, control: dict, exc: Exception) -> dict:
    """The row of a claim whose evaluation stopped: NOT_COMPUTABLE, with the error. The run goes on."""
    c = claim_of(cid)
    row = {"id": cid, "claim": c["claim"], "source": c["source"], "reading": READING[cid], "note": NOTES.get(cid, ""),
           "criterion": criterion_of(cid), "committed": committed["q"], "baseline_rerun": None, "current": None,
           "ps": {"committed": committed["ps"], "baseline_rerun": None, "current": None}, "info": {},
           "info_committed": committed["info"], "rule": committed["rule"], "checks": [], "problems": [],
           "lines": [], "joint": None,
           "moved": [], "labels_changed": [], "responded": {}, "stopped": True, "status": "NOT_COMPUTABLE",
           "why": "the evaluation stopped (" + brief(f"{type(exc).__name__}: {exc}", 260) + ")"}
    if cid in control:
        row["control"] = control[cid]
    return row


def claim_rows(committed: dict, base: dict, cur: dict, r744: dict) -> list:
    """The thirty rows. C16 comes from R744's verdict. An error in the evaluation of one claim does not stop the run:
    that claim is NOT_COMPUTABLE."""
    control = controls()
    rows = []
    for cid in CLAIM_IDS:
        if cid == "C16":
            rows.append(c16_row(r744))
            continue
        try:
            rows.append(claim_row(cid, committed, base, cur, control))
        except Exception as exc:  # noqa: BLE001 -- recorded in the row, see stopped_row()
            rows.append(stopped_row(cid, committed[cid], control, exc))
    return rows


def r712_statuses() -> dict:
    rep = json.loads(R712_REPORT.read_text(encoding="utf-8"))
    return {"verdict": rep["verdict"], "statuses": {r["id"]: r["status"] for r in rep["rows"]},
            "current_sha256": rep.get("input_hashes", {}).get("current")}


def report_of(rows: list, old: dict, cur: dict, rehearsal: bool) -> dict:
    for r in rows:
        r["r712_status"] = old["statuses"].get(r["id"])
    statuses = [r["status"] for r in rows]
    c16 = next(r for r in rows if r["id"] == "C16")
    return {
        "round": "R745",
        "rehearsal": "the baseline stands in the place of the current corpus: no result" if rehearsal else None,
        "registration": {"file": REGISTRATION.relative_to(ROOT).as_posix(), "text_sha256": PINS["registration"]},
        "script_text_sha256": text_sha(Path(__file__)), "python": sys.version.split()[0],
        "inputs": {"baseline_sha256": BASELINE_SHA256, "current_sha256": CURRENT_SHA256, **{
            k: v for k, v in PINS.items() if k != "registration"}},
        "constants": {"band_z": BAND_Z, "joint_all": JOINT_ALL, "joint_cap": JOINT_CAP, "mc_criterion": MC_CRITERION,
                      "r712_matches": {f"{a}.{b}": n for (a, b), n in R712_MATCHES.items()},
                      "mc_reproduction": {f"{a}.{b}": n for (a, b), n in MC_REPRODUCTION.items()},
                      "r744_to_c16": R744_TO_C16, "tolerance": TOLERANCE, "criterion": CRITERION,
                      "unmet_is": {k: v[0] for k, v in UNMET_IS.items()}, "c20_flagged": list(C20_FLAGGED),
                      "c22_parser": C22_PARSER},
        "rows": rows, "verdict": verdict_of(statuses),
        "known_before_the_run": f"C16 is {c16['status']} by R744's committed verdict {c16['current']['r744_verdict']}"
                                + (": the verdict SYNOPSIS_REVISED was known before the run"
                                   if c16["status"] == "FAILS" else ""),
        "verdict_of_the_other_29": verdict_of([r["status"] for r in rows if r["id"] != "C16"]),
        "by_status": {s: [r["id"] for r in rows if r["status"] == s] for s in STATUSES},
        "r712": {"verdict": old["verdict"], "by_status": {
            s: sorted(k for k, v in old["statuses"].items() if v == s) for s in sorted(set(old["statuses"].values()))}},
        "changed_against_r712": [{"id": r["id"], "r712": r["r712_status"], "r745": r["status"]} for r in rows
                                 if r["r712_status"] != r["status"]],
        "run_errors": {s: plain(v["error"]) for s, v in cur["runs"].items() if v["error"]},
        "side_errors": {k: plain(cur[f"{k}_error"]) for k in ("notation", "under_l") if cur[f"{k}_error"]},
    }


def write_outputs(report: dict, folder: Path = None) -> list:
    """The report, the table and the results text: to their places in the repository, or all three into `folder`.
    The three texts are made and encoded before the first file is opened (a character that UTF-8 cannot hold, such
    as half a surrogate pair out of an error's text, is written as its escape)."""
    paths = [OUT_JSON, OUT_TSV, OUT_RESULTS] if folder is None else [folder / p.name for p in
                                                                     (OUT_JSON, OUT_TSV, OUT_RESULTS)]
    as_json = json.dumps(report, ensure_ascii=False, indent=1, default=str) + "\n"
    buf = io.StringIO()
    wr = csv.writer(buf, delimiter="\t", lineterminator="\n")
    wr.writerow(["id", "status", "r712_status", "source", "claim", "committed", "current", "why"])
    for r in report["rows"]:
        wr.writerow([r["id"], r["status"], r["r712_status"], r["source"], r["claim"],
                     json.dumps(r["committed"], ensure_ascii=False, default=str),
                     json.dumps(r["current"], ensure_ascii=False, default=str), r["why"]])
    del _out[:]
    write_results(report)
    data = [text.encode("utf-8", "backslashreplace") for text in (as_json, buf.getvalue(), "\n".join(_out) + "\n")]
    for p, encoded in zip(paths, data):
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(encoded)
    return paths


def fmt(v) -> str:
    if v is None:
        return "?"
    if isinstance(v, float):
        return f"{v:.4g}"
    return str(v)


MODES = ("--check", "--table", "--baseline")


def main(argv: list) -> dict:
    if len(argv) > 1 or (argv and argv[0] not in MODES):
        raise SystemExit(f"unknown arguments {argv}: one of {', '.join(MODES)}, or none for the registered run")
    registered = not argv
    committed = gates(registered)
    if "--table" in argv:
        print("\n".join(registered_table(committed)))
        return {"table": registered_table(committed)}
    if "--check" in argv:
        for cid, r in committed.items():
            print(cid, json.dumps(r["q"], ensure_ascii=False), "| numbers of the rule:", len(r["ps"]),
                  "Monte Carlo:", len(r["mc"]), "| checks:", len(r["checks"]))
        print(f"{len(committed)} claims read from the committed results files; "
              f"{sum(len(v) for v in SOURCE_LINES.values())} cited source lines as registered")
        return {"committed": {k: v["q"] for k, v in committed.items()}}
    r744 = json.loads(R744_REPORT.read_text(encoding="utf-8"))
    old = r712_statuses()
    check_reports(r744, old)
    base = side("baseline", r712().BASELINE, strict=True)
    rehearsal = "--baseline" in argv
    # --baseline: the baseline in the place of the current corpus, a rehearsal of the whole run; its outputs go into
    # the round's run cache (RUNS_DIR, which the repository does not track), and no file of the current corpus is
    # opened
    cur = base if rehearsal else side("current", current_corpus(), strict=False)
    report = report_of(claim_rows(committed, base, cur, r744), old, cur, rehearsal)
    paths = write_outputs(report, RUNS_DIR / "rehearsal" if rehearsal else None)
    if rehearsal:
        for r in report["rows"]:
            print(f"{r['id']} {r['status']:<17} {r['why'][:110]}")
        print("REHEARSAL (the baseline in the place of the current corpus; no result). Outputs:",
              ", ".join(p.as_posix() for p in paths))
    else:
        print("\n".join(_out))
    return report


def wrapped(prefix: str, items: list, width: int = 112) -> None:
    """Lines of the results text: `items` joined by '; ' after `prefix`, broken before `width`."""
    line = prefix
    for i, item in enumerate(items):
        piece = item + ("; " if i < len(items) - 1 else "")
        if len(line) + len(piece) > width and line.strip() and line != prefix:
            w(line.rstrip())
            line = " " * 8 + piece
        else:
            line += piece
    w(line.rstrip())


def write_row(row: dict) -> None:
    """The lines of one claim in the results text."""
    old = f"   [R712: {row['r712_status']}]" if row["r712_status"] != row["status"] else ""
    w(f"  {row['id']} {row['status']:<17} {row['claim']}{old}")
    w(f"      read: {row['reading']}")
    if row.get("note"):
        w(f"      note: {row['note']}")
    if row.get("control"):
        w(f"      positive control of the source round (R712's table; read, not rerun): {row['control']['status']}")
    cur = row["current"] or {}
    for k, cv in row["committed"].items():
        w(f"      {k:<20} {fmt(cv):>14} -> {fmt(cur.get(k))}")
    if row["id"] == "C16":
        for k, v in cur.items():
            w(f"      {k:<20} {fmt(v)}")
    numbers = [f"{k} = {v:.6g}" for k, v in ((row["ps"] or {}).get("current") or {}).items()
               if not isinstance(cur.get(k), float)]
    if numbers:
        wrapped("      the rule reads: ", numbers)
    if row["id"] == "C20" and row["info"].get("flagged") is not None:
        w(f"      T3 flags: {'; '.join(row['info']['flagged']) or '(none)'}")
    if row["id"] == "C20" and row["info"].get("t3_rows"):
        wrapped("      T3's effects (observed fraction minus the null's): ",
                [f"{x['token']} {x['obs_frac'] - x['null_frac']:+.3f}" for x in row["info"]["t3_rows"]
                 if not x["verdict"].startswith("[")])
    note = (row.get("notation") or {}).get("current")
    if row["id"] == "C13" and note:
        w(f"      the notation rule: {note['notation_words']} words set aside; residue "
          f"{fmt(note['q']['residue'])}, {note['q']['residue_pct']:.2f}% of {note['everything_written']} (the "
          f"legacy reader: {row['legacy_status']})")
    if row["id"] in ("C10", "C11") and note:
        w(f"      notation words: {note['tokens']} tokens of {note['types']} types (the legacy reader: "
          f"{row['legacy_status']}); R572's tier of those types before its v3 moves, from R742's capture: "
          f"{note['tiers_of_the_types_in_the_capture'] or 'none'}")
        for corner in ("worst", "best"):
            c = (note.get("corners") or {}).get(corner)
            if c:
                is_met = row.get(f"met_at_the_{corner}_corner")
                w(f"        set aside, {corner} corner: READ {c['read']:.2f}%, FUNCTION {c['func']:.2f}%, OPAQUE "
                  f"{c['opaque']:.2f}% of {fmt(c.get('types', c.get('tokens')))}: the criterion is "
                  f"{'met' if is_met else 'not met'}")
    if row["id"] == "C22" and (row.get("under_L") or {}).get("current"):
        under = row["under_L"]["current"]
        w(f"      under parser L, {under['shuffles']} shuffles for each test (R733's registered stream); a test's "
          f"calls are the labels that R525's rule gives over the p, and for H1, H2 and H4 over the effect as well, "
          f"plus and minus {under['band_se']:g} standard errors")
        for t, x in under["tests"].items():
            beside = ("" if x["calls_at_r733s_width"] == x["calls"] else
                      f"; at R733's {under['r733s_band_se']:g} standard errors {x['calls_at_r733s_width']}")
            w(f"      under L, {t}: {x['label']} (p = {x['p']:.6f}, {x['n_units']} units; calls {x['calls']}{beside})")
        w(f"      R525's own parser: {row['legacy_status']}")
    if row["lines"]:
        j, n = row["joint"], len(row["lines"])
        if j["uncounted"]:
            w(f"      Monte Carlo p values: {n}; {len(j['tried'])} lie at their lines, too many to count")
        elif not j["tried"]:
            w(f"      Monte Carlo p values: {n}; none changes a quantity at an end of its interval")
        else:
            w(f"      Monte Carlo p values: {n}; tried together: {len(j['tried'])}; the claim is met in {j['met']} of "
              f"the {j['combinations']} combinations")
        for x in row["lines"]:
            if len(set(x["met_at_low_printed_high"])) > 1:
                w(f"        {x['name']} = {fmt(x['p'])} ({x['replicates']} replicates), interval "
                  f"[{x['interval'][0]:.4f}, {x['interval'][1]:.4f}]: alone, met at low / printed / high "
                  f"{x['met_at_low_printed_high']}")
    if row["status"] == "FAILS" and row["why"].startswith("labels changed"):
        w("      " + ("a label has changed" if row["criterion"] == "True" else
                      "the criterion is met and a label has changed")
          + ": FAILS says that the synopsis sentence no longer describes what the source computes; the labels "
            "above say in which direction")
    if row["why"]:
        w(f"      why: {row['why']}")


def write_results(r: dict) -> None:
    w("R745 -- THE SYNOPSIS ON COMPUTED QUANTITIES")
    w("=" * 100)
    if r["rehearsal"]:
        w(f"REHEARSAL: {r['rehearsal']}")
    w(f"registration {r['registration']['file']} (text sha256 {r['registration']['text_sha256'][:16]}); baseline "
      f"{r['inputs']['baseline_sha256'][:16]}; current corpus {r['inputs']['current_sha256'][:16]}")
    w()
    w("CLAIMS (committed value -> current-corpus value; status; R712's status in brackets where it differs)")
    w("  'tried together': each Monte Carlo p at the lower end of its interval, as printed and at the upper end, in")
    w("  every combination; 'met in a of b combinations' is a count of these, no probability")
    for row in r["rows"]:
        mark = len(_out)
        try:
            write_row(row)
        except Exception as exc:  # noqa: BLE001 -- the report holds the row; the text says that its lines are missing
            del _out[mark:]
            w(f"  {row.get('id')} {row.get('status')}   (the lines of this claim could not be written: "
              + brief(f"{type(exc).__name__}: {exc}", 160) + "; the report holds the row)")
    w()
    w(f"VERDICT: {r['verdict']}")
    w(f"  {r['known_before_the_run']}")
    w(f"  the other 29 claims alone would give: {r['verdict_of_the_other_29']}")
    for s in STATUSES:
        if r["by_status"][s]:
            w(f"  {s}: {', '.join(r['by_status'][s])}")
    w("  rule: REVISED iff a claim FAILS; UNVERIFIED_IN_PART iff otherwise a claim is ON_THE_LINE, TURNS_ON_NOTATION,")
    w("        NOT_COMPUTABLE, NOT_REPRODUCED or NOT_DECIDED; HOLDS otherwise.")
    w("  a status says how one claim reads on the current corpus by its source's statistic; a null claim that HOLDS is")
    w("  'not detected, as before', not 'absent' (the control status of its source round stands in its row)")
    w()
    w(f"AGAINST R712 (its verdict on the current corpus: {r['r712']['verdict']})"
      + (" -- REHEARSAL: R712's statuses are of the current corpus, these of the baseline" if r["rehearsal"] else ""))
    for x in r["changed_against_r712"]:
        w(f"  {x['id']}: {x['r712']} -> {x['r745']}")
    if not r["changed_against_r712"]:
        w("  no status differs")
    if r["run_errors"] or r["side_errors"]:
        w()
        w("ERRORS on the current corpus")
        for s, e in list(r["run_errors"].items()) + list(r["side_errors"].items()):
            w(f"  {s}: {last_line(e)[:160]}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    main(sys.argv[1:])
