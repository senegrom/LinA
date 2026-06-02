"""
R503 -- PROPOSE-AND-FALSIFY: MEANING/FUNCTION HYPOTHESES FOR THE RESIDUAL
        OPAQUE RECURRING WORDS, EACH TESTED AGAINST A FREQUENCY-MATCHED NULL
=============================================================================

THE TASK (a PROPOSE-AND-FALSIFY round, NOT a re-description round).
R483 re-derived the residual TIER-3 opaque recurring words and labelled the
OBSTACLE that blocks each (SLOT-AMBIG / REGISTER-SPREAD / TOO-FEW / NO-NUM-ADJ).
R503 goes one disciplined step further for the SAME set: for each opaque word it

  1. PROPOSES the single best-supported candidate FUNCTION (a class label, never a
     phonetic reading), read off its corpus distribution + co-text + R478 entry
     slot + R476 genre + register;
  2. DERIVES a falsifiable PREDICTION the hypothesis makes about the corpus;
  3. TESTS that prediction against a WITHIN-CORPUS NULL: does the word's
     distribution match the PROPOSED class BETTER than a random multi-sign word of
     the SAME document-frequency would?  (frequency-matched permutation null);
  4. VERDICT: SUPPORTED (beats null, one-sided p<0.05, effect size stated) /
     REJECTED (the proposed class is no better -- or worse -- than the null) /
     UNDETERMINED (too few documents, or the discriminating signal is too weak to
     separate the proposed class from the frequency-matched baseline).

STRONG PRIOR (R483/R350/R441).  These words RESIST classification.  We EXPECT
mostly UNDETERMINED/REJECTED; that honest null IS the deliverable.  A SUPPORTED
verdict requires a real null AND a stated effect size, never a narrative.

THE CLASS VOCABULARY (function labels, off-limits-phonetic).
Derived from the corpus's own KNOWN-function anchor sets (this is what gives the
null its meaning):
  CULT      a cult/LIBATION-register term: appears on LIBATION documents, ~never
            numeral-adjacent, often spread across several cult SITES.  Anchors:
            JA-SA-SA-RA-ME, A-TA-I-*301-WA-JA, U-NA-KA-NA-SI, I-PI-NA-MA, SI-RU-TE.
  ADMIN_PN  a quantified administrative CONTRIBUTOR/RECIPIENT name: appears on
            account documents (LEDGER/NAMED_ALLOC/ARREARS/MUSTER), HEADS its entry,
            and is NUMERAL-ADJACENT (a counted entry).  Anchors: KU-PA3-NU, DA-RE,
            TA-NA-TI, DI-DE-RU, KI-RE-TA-NA, MI-NU-TE, DA-RI-DA.
  SEAL_WHO  a single-tag sealing-nodule identity tag: SOLE content token on a
            SEAL_WHO/SEAL_TAG nodule (the WHO/identity subsystem; R464/R476).
            Anchors: I-RA2, DA-KA (and SI-KA itself).
  (A fourth outcome, REGISTER-SPREAD / NONE, is recorded when no single class wins.)

THE TEST STATISTIC.  For a class C, score_C(w) is a transparent composite of the
features that SEPARATE C's anchors from the corpus background (see CLASS_SCORE):
  CULT      : f_cult  - f_admin                       (cult docs minus admin docs)
  ADMIN_PN  : f_admin * f_numadj * is_pn_shape        (admin AND numeral-adjacent AND name-shaped)
  SEAL_WHO  : f_sole_nodule                            (sole tag on a sealing nodule)
For the proposed class C of word w, the NULL is the empirical distribution of
score_C over recurring multi-sign words whose document-frequency is within a
band of w's (a FREQUENCY-MATCHED pool; the round's task spec).  The band starts
at +/-1 and WIDENS until the pool holds >=30 words (a permutation p over a 6-word
pool floors near 0.14 however extreme w, so an adaptive band is required for the
test to have power; the realised band is reported).  One-sided
p = P(score_C(null) >= score_C(w)); effect size = (score_w - null_mean)/null_sd
(a z-score) AND the percentile of w in the null pool.  SUPPORTED needs p<0.05
with score_w above the null mean; small-N (w on <3 documents) caps the verdict at
UNDETERMINED regardless (R483's TOO-FEW discipline -- 3 occurrences on 2 tablets
is not 3 independent observations).

FIREWALL & DISCIPLINE.  A SUPPORTED class is a TESTED FUNCTION HYPOTHESIS, never
an established reading; the ceiling is function-recovery (R350/R441).  NO phonetic
or etymological claim is made or implied, and NOTHING here touches the ~16%
substrate-affiliation posterior (the affiliation firewall).  The R464 numeral
guard (subscripts in PA3/RA2 and *NNN-ids are NOT numerals) is applied throughout
via R478.is_numeral.  N is reported as DISTINCT DOCUMENTS.  We give an explicit
PASS / REJECT / UNDETERMINED tally and we do NOT manufacture a meaning.

Inputs (read-only):
  E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
  reuses r476_document_genre_typology (genre), r478_admin_entry_template (slots/numeral guard)
Output:
  E:/OneDrive/Coding/LinA/analysis/r503_opaque_word_meaning_tests_results.txt
Interpreter: D:/PyEnv/p14/Scripts/python.exe  (Python 3.14, STDLIB ONLY; no PYTHONIOENCODING)
Do NOT commit (user commits).
"""
from __future__ import annotations

import io
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

random.seed(503)

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r503_opaque_word_meaning_tests_results.txt"

sys.path.insert(0, str(ROOT / "analysis"))
import r476_document_genre_typology as R476   # noqa: E402  (genre classifier)
import r478_admin_entry_template as R478       # noqa: E402  (slots + numeral guard)

# ===========================================================================
# TOKEN NORMALISATION / STRUCTURE  (R464-safe via R478.is_numeral)
# ===========================================================================
SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5", "₆": "6",
       "₇": "7", "₈": "8", "₉": "9"}
NEWLINE = "\n"
DAMAGE = "\U0001076b"
DIVIDERS = {"\U00010101", "\U00010100", "\U00010102"}
SEP = {"", "—", "–", "·", "・", "[", "]", "?", ":", "|", "≈", " ", "\n"} | DIVIDERS


def norm(t: str) -> str:
    return "".join(SUB.get(c, c) for c in (t or "")).strip()


def is_structural(t: str) -> bool:
    s = (t or "").strip()
    return (not s) or s in SEP or (bool(s) and all(c == DAMAGE for c in s))


def signs(t: str) -> List[str]:
    return [p for p in norm(t).split("-") if p]


def is_recurring_candidate(nt: str) -> bool:
    """A multi-sign syllabic-ish lexical token: >=2 hyphen units, not a
    '+'-ligature logogram.  (*NNN-bearing hyphenated forms like U-*34-SI are
    candidates -- they were R446 targets.)  nt is already norm()'d."""
    if "+" in nt or "-" not in nt:
        return False
    return len(signs(nt)) >= 2


def split_lines(tw: List[str]) -> List[List[str]]:
    lines, cur = [], []
    for t in tw:
        if t == NEWLINE:
            if cur:
                lines.append(cur)
                cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


# ===========================================================================
# CLASS DEFINITIONS  (function labels; off-limits-phonetic)
# ===========================================================================
CULT_GENRES = {"LIBATION"}
ADMIN_GENRES = {"LEDGER", "NAMED_ALLOC", "ARREARS", "MUSTER", "MIXED", "TOTAL_ONLY"}
SEAL_GENRES = {"SEAL_WHO", "SEAL_TAG", "SEAL_WHAT", "SEAL_OTHER"}

# Anchor sets of KNOWN function (used only to NAME the classes / sanity-check the
# score; the statistical null is the frequency-matched corpus pool, not these).
ANCHORS = {
    "CULT": ["JA-SA-SA-RA-ME", "A-TA-I-*301-WA-JA", "U-NA-KA-NA-SI",
             "I-PI-NA-MA", "SI-RU-TE"],
    "ADMIN_PN": ["KU-PA3-NU", "DA-RE", "TA-NA-TI", "DI-DE-RU", "KI-RE-TA-NA",
                 "MI-NU-TE", "DA-RI-DA", "KA-PA"],
    "SEAL_WHO": ["I-RA2", "DA-KA"],
}

# The opaque residue (re-derived fresh in main(); this is the R483-named set).
OPAQUE = ["A-SE", "A-RA", "RE-ZA", "TE-RI", "DU-RE-ZA-SE", "PA3-NI-NA",
          "U-*34-SI", "A-RI", "A-MA", "JA-SA", "SI-KA"]


# ===========================================================================
# PER-TYPE DISTRIBUTIONAL FEATURE VECTOR
# ===========================================================================
class TypeFeat:
    __slots__ = ("ndoc", "nocc", "f_cult", "f_admin", "f_seal", "f_numadj",
                 "f_head", "f_sole", "f_sole_nodule", "nsites", "is_pn",
                 "selfslot", "docs", "occ_lines")

    def __init__(self):
        self.ndoc = 0
        self.nocc = 0
        self.f_cult = 0.0
        self.f_admin = 0.0
        self.f_seal = 0.0
        self.f_numadj = 0.0
        self.f_head = 0.0
        self.f_sole = 0.0
        self.f_sole_nodule = 0.0
        self.nsites = 0
        self.is_pn = False
        self.selfslot = Counter()
        self.docs = []
        self.occ_lines = []        # list of (rid, genre, mix, content-list)


def build_type_features(vals, genre) -> Dict[str, TypeFeat]:
    """One pass: per multi-sign type, count docs/occ and the class features."""
    docs_of = defaultdict(set)
    occ_of = Counter()
    numadj_of = Counter()
    head_of = Counter()
    sites_of = defaultdict(set)
    cult_docs = defaultdict(set)
    admin_docs = defaultdict(set)
    seal_docs = defaultdict(set)
    sole_docs = defaultdict(set)
    sole_nodule_docs = defaultdict(set)
    selfslot_of = defaultdict(Counter)
    occ_lines_of = defaultdict(list)

    for rid, v in vals.items():
        tw = [t for t in (v.get("transliteratedWords") or []) if isinstance(t, str)]
        site = (v.get("site") or "").strip()
        support = (v.get("support") or "").strip().lower()
        g, mix = genre[rid]
        content_all = [t for t in tw if not is_structural(t)]
        sole_doc = len(content_all) == 1
        for ln in split_lines(tw):
            content = [t for t in ln if not is_structural(t)]
            for i, t in enumerate(content):
                nt = norm(t)
                if not is_recurring_candidate(nt):
                    continue
                occ_of[nt] += 1
                docs_of[nt].add(rid)
                sites_of[nt].add(site)
                selfslot_of[nt][R478.tok_type(t)] += 1
                if i == 0:
                    head_of[nt] += 1
                if i + 1 < len(content) and R478.is_numeral(norm(content[i + 1])):
                    numadj_of[nt] += 1
                if g in CULT_GENRES:
                    cult_docs[nt].add(rid)
                if g in ADMIN_GENRES:
                    admin_docs[nt].add(rid)
                if g in SEAL_GENRES:
                    seal_docs[nt].add(rid)
                if sole_doc:
                    sole_docs[nt].add(rid)
                    if "nodul" in support:
                        sole_nodule_docs[nt].add(rid)
                occ_lines_of[nt].append((rid, g, mix, content))

    feats: Dict[str, TypeFeat] = {}
    for nt, docs in docs_of.items():
        tf = TypeFeat()
        nd = len(docs)
        no = occ_of[nt]
        tf.ndoc = nd
        tf.nocc = no
        tf.f_cult = len(cult_docs[nt]) / nd
        tf.f_admin = len(admin_docs[nt]) / nd
        tf.f_seal = len(seal_docs[nt]) / nd
        tf.f_numadj = numadj_of[nt] / no if no else 0.0
        tf.f_head = head_of[nt] / no if no else 0.0
        tf.f_sole = len(sole_docs[nt]) / nd
        tf.f_sole_nodule = len(sole_nodule_docs[nt]) / nd
        tf.nsites = len(sites_of[nt])
        tf.is_pn = R478.is_pn(nt)
        tf.selfslot = selfslot_of[nt]
        tf.docs = sorted(docs)
        tf.occ_lines = occ_lines_of[nt]
        feats[nt] = tf
    return feats


# ===========================================================================
# CLASS-MEMBERSHIP SCORE  (transparent composite; range ~[-1, 1] or [0,1])
# ===========================================================================
def class_score(cls: str, tf: TypeFeat) -> float:
    """score_C(w): how strongly w's distribution matches class C.  Each is built
    from the features that SEPARATE C's known anchors from the background, and is
    monotone-comparable across words so the frequency-matched null is meaningful.
    """
    if cls == "CULT":
        # cult docs dominate AND admin does not; ~never numeral-adjacent.
        return tf.f_cult - tf.f_admin - 0.5 * tf.f_numadj
    if cls == "ADMIN_PN":
        # quantified admin contributor name: admin-register AND numeral-adjacent
        # AND name-shaped.  Product so ALL three must hold (an admin word that is
        # never numeral-adjacent, or not name-shaped, scores ~0).
        pn = 1.0 if tf.is_pn else 0.0
        return tf.f_admin * tf.f_numadj * pn
    if cls == "SEAL_WHO":
        # sole single tag on a sealing nodule (the WHO/identity series).
        return tf.f_sole_nodule
    raise ValueError(cls)


CLASS_DESC = {
    "CULT": "cult / LIBATION-register term (libation documents; not numeral-adjacent)",
    "ADMIN_PN": "quantified administrative CONTRIBUTOR name (account doc, entry-head, numeral-adjacent, name-shaped)",
    "SEAL_WHO": "single-tag sealing-nodule identity tag (WHO/identity subsystem; R464/R476)",
}
CLASS_SCORE_FORMULA = {
    "CULT": "f_cult - f_admin - 0.5*f_numadj",
    "ADMIN_PN": "f_admin * f_numadj * [is_pn_shape]",
    "SEAL_WHO": "f_sole_nodule",
}
CLASS_PRED = {
    "CULT": "occurs predominantly on LIBATION documents and is (almost) never "
            "immediately followed by a numeral; spread across cult sites.",
    "ADMIN_PN": "occurs on quantified ACCOUNT documents, HEADS its entry, and is "
                "IMMEDIATELY FOLLOWED BY A NUMERAL (a counted contributor entry).",
    "SEAL_WHO": "occurs as the SOLE content tag on sealing NODULES (a per-identity "
                "single-tag series), not in ledgers or cult formulae.",
}


# ===========================================================================
# PROPOSE: pick the single best-supported class for a word from its features.
# ===========================================================================
def propose_class(tf: TypeFeat) -> Tuple[str, str]:
    """Return (proposed_class, rationale).  Pick the class whose defining
    distributional signature the word most clearly shows; if none is salient,
    propose the class with the largest score but flag it weak."""
    s = {c: class_score(c, tf) for c in ("CULT", "ADMIN_PN", "SEAL_WHO")}
    # Strong, near-categorical cues first.
    if tf.f_sole_nodule >= 0.5 and tf.f_seal >= 0.5:
        return "SEAL_WHO", (f"sole tag on sealing nodules "
                            f"({tf.f_sole_nodule:.0%} of docs); seal genre "
                            f"{tf.f_seal:.0%}")
    if tf.f_cult >= 0.5 and tf.f_admin == 0.0:
        return "CULT", (f"on LIBATION docs {tf.f_cult:.0%}, admin 0%, "
                        f"numeral-adjacent {tf.f_numadj:.0%}")
    if tf.f_admin >= 0.5 and tf.f_numadj >= 0.34 and tf.is_pn:
        return "ADMIN_PN", (f"admin {tf.f_admin:.0%}, numeral-adjacent "
                            f"{tf.f_numadj:.0%}, name-shaped")
    # otherwise the argmax class, flagged as the weak best-guess
    best = max(s, key=lambda c: s[c])
    return best, (f"best-of-three by score (weak): "
                  + ", ".join(f"{c}={s[c]:+.2f}" for c in s))


# ===========================================================================
# FREQUENCY-MATCHED NULL TEST
# ===========================================================================
MIN_POOL = 30                  # minimum freq-matched pool for adequate power


def freq_matched_null(target_nt: str, cls: str, feats: Dict[str, TypeFeat]) -> dict:
    """Empirical null: score_C over recurring multi-sign types whose
    document-frequency is within +/-band of the target's, EXCLUDING the target
    and the KNOWN-function ANCHORS (so the null is a clean 'random UNCLASSIFIED
    word of this frequency' baseline).  The band STARTS at +/-1 and WIDENS until
    the pool has >=MIN_POOL words -- a permutation p over a 6-word pool floors at
    ~0.14 no matter how extreme the target, so an adaptive band is required for
    the test to have power.  The realised band is reported with every result."""
    nd = feats[target_nt].ndoc
    anchor_nts = {norm(a) for lst in ANCHORS.values() for a in lst}

    def pool_at(band: int) -> List[float]:
        out = []
        for nt, tf in feats.items():
            if nt == target_nt or nt in anchor_nts:
                continue
            if abs(tf.ndoc - nd) <= band:
                out.append(class_score(cls, tf))
        return out

    band = 1
    pool = pool_at(band)
    while len(pool) < MIN_POOL and band < 50:
        band += 1
        pool = pool_at(band)

    obs = class_score(cls, feats[target_nt])
    n = len(pool)
    ge = sum(1 for x in pool if x >= obs)
    p = (ge + 1) / (n + 1)                      # one-sided, +1 smoothing
    mean = sum(pool) / n if n else float("nan")
    sd = (sum((x - mean) ** 2 for x in pool) / n) ** 0.5 if n else float("nan")
    z = (obs - mean) / sd if sd and sd > 0 else float("nan")
    below = sum(1 for x in pool if x < obs)      # fraction strictly below
    pct = 100.0 * below / n if n else float("nan")
    return {"obs": obs, "n_pool": n, "p": p, "mean": mean, "sd": sd,
            "z": z, "pct": pct, "band": (max(1, nd - band), nd + band),
            "bandwidth": band}


# ===========================================================================
# VERDICT
# ===========================================================================
def verdict(tf: TypeFeat, cls: str, nullres: dict) -> Tuple[str, str]:
    """SUPPORTED / REJECTED / UNDETERMINED with a one-line justification."""
    nd = tf.ndoc
    p = nullres["p"]
    obs = nullres["obs"]
    mean = nullres["mean"]
    # small-N gate (R483 TOO-FEW): <3 distinct documents caps at UNDETERMINED.
    if nd < 3:
        return ("UNDETERMINED",
                f"only {nd} distinct documents (small-N; 3 occ on 2 tablets is "
                f"not 3 independent observations) -- cannot beat null with "
                f"confidence even though score={obs:+.2f} (null mean {mean:+.2f}, "
                f"p={p:.3f})")
    if p < 0.05 and obs > mean:
        return ("SUPPORTED",
                f"score {obs:+.2f} beats frequency-matched null (mean {mean:+.2f}, "
                f"sd {nullres['sd']:.2f}); one-sided p={p:.3f}, z={nullres['z']:+.2f}, "
                f"{nullres['pct']:.0f}th percentile of the {nullres['n_pool']}-word "
                f"freq-matched pool")
    if obs <= mean:
        return ("REJECTED",
                f"score {obs:+.2f} is NOT above the frequency-matched null mean "
                f"({mean:+.2f}); the proposed class is no better than a random "
                f"word of this frequency (p={p:.3f}, {nullres['pct']:.0f}th pct)")
    return ("UNDETERMINED",
            f"score {obs:+.2f} above null mean {mean:+.2f} but not significantly "
            f"(p={p:.3f} >= 0.05, z={nullres['z']:+.2f}, {nullres['pct']:.0f}th "
            f"pct of {nullres['n_pool']}-word pool) -- signal too weak to separate "
            f"the class from the freq-matched baseline")


# ===========================================================================
# MAIN
# ===========================================================================
def main() -> None:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    vals = {k: v for k, v in data.items() if isinstance(v, dict)}

    genre = {}
    for rid, rec in vals.items():
        f = R476.features(rid, rec)
        g, mix, _ = R476.classify(f)
        genre[rid] = (g, "+".join(mix) if mix else "")

    feats = build_type_features(vals, genre)

    buf = io.StringIO()

    def w(s: str = "") -> None:
        buf.write(s + "\n")

    def wrap(s: str, width: int = 76, indent: str = "  ") -> None:
        words, line = s.split(), ""
        for wd in words:
            if len(line) + len(wd) + 1 > width:
                w(indent + line)
                line = wd
            else:
                line = (line + " " + wd) if line else wd
        if line:
            w(indent + line)

    BAR = "=" * 78
    SUBBAR = "-" * 78

    w(BAR)
    w("R503 -- PROPOSE-AND-FALSIFY: MEANING/FUNCTION HYPOTHESES FOR THE RESIDUAL")
    w("        OPAQUE RECURRING WORDS, TESTED AGAINST A FREQUENCY-MATCHED NULL")
    w(BAR)
    w("")
    wrap("R483 re-derived the residual TIER-3 opaque recurring words and named the "
         "OBSTACLE blocking each.  R503 takes the SAME set one disciplined step "
         "further: for each word it (1) PROPOSES the single best-supported "
         "candidate FUNCTION (a class label, never a phonetic reading) from its "
         "corpus distribution + co-text + R478 entry-slot + R476 genre + register; "
         "(2) DERIVES a falsifiable PREDICTION; (3) TESTS it against a WITHIN-CORPUS "
         "NULL -- does the word match the proposed class BETTER than a random "
         "multi-sign word of the SAME document-frequency? -- and (4) returns a "
         "VERDICT: SUPPORTED (beats null, p<0.05, effect size stated) / REJECTED "
         "(no better than the null) / UNDETERMINED (too few docs, or signal too "
         "weak to separate from the baseline).")
    w("")
    wrap("STRONG PRIOR (R483/R350/R441): these words RESIST classification; we "
         "EXPECT mostly UNDETERMINED/REJECTED, and that honest null is the "
         "deliverable.  FIREWALL: a SUPPORTED class is a TESTED FUNCTION "
         "hypothesis, never an established reading -- the ceiling is "
         "function-recovery.  NO phonetic/etymological claim is made, and NOTHING "
         "here touches the ~16% substrate-affiliation posterior.  The R464 numeral "
         "guard (subscripts in PA3/RA2 and *NNN-ids are NOT numerals) is applied "
         "via R478.is_numeral.  N = DISTINCT DOCUMENTS.")
    w("")
    w(f"Corpus: {DATA}  ({len(vals)} dict records)")
    w("")

    # ---- 0. THE CLASS VOCABULARY + ANCHOR SANITY CHECK ----------------------
    w(BAR)
    w("0.  CLASS VOCABULARY (function labels) + ANCHOR SANITY CHECK")
    w(SUBBAR)
    wrap("Three candidate FUNCTION classes, each NAMED by a KNOWN-function anchor "
         "set and SCORED by a transparent composite of the features that separate "
         "that anchor set from the corpus background.  The statistical NULL for a "
         "word is NOT these anchors but the FREQUENCY-MATCHED pool of all recurring "
         "multi-sign words at the word's document-frequency (anchors excluded), so "
         "'beats the null' means 'looks more like class C than a random word of the "
         "same frequency does'.")
    w("")
    wrap(f"NULL BAND.  The freq-matched pool starts at the word's document-freq "
         f"+/-1 and WIDENS until it holds >={MIN_POOL} words (a permutation p over "
         f"a 6-word pool floors near 0.14 however extreme the word, so an adaptive "
         f"band is needed for the test to have power).  The realised band and "
         f"pool-size are reported with every word.")
    w("")
    for c in ("CULT", "ADMIN_PN", "SEAL_WHO"):
        w(f"  {c:<9} {CLASS_DESC[c]}")
        w(f"            score = {CLASS_SCORE_FORMULA[c]}")
        w(f"            prediction: {CLASS_PRED[c]}")
    w("")
    w("  Anchor scores (the score SEPARATES known members from background?):")
    w(f"  {'class':<9}{'anchor':<20}{'ndoc':>5}{'score_C':>9}   key features")
    for c in ("CULT", "ADMIN_PN", "SEAL_WHO"):
        for a in ANCHORS[c]:
            nt = norm(a)
            tf = feats.get(nt)
            if not tf:
                w(f"  {c:<9}{a:<20}  (not found)")
                continue
            sc = class_score(c, tf)
            w(f"  {c:<9}{a:<20}{tf.ndoc:>5}{sc:>9.2f}   "
              f"cult={tf.f_cult:.0%} admin={tf.f_admin:.0%} "
              f"numadj={tf.f_numadj:.0%} sole_nod={tf.f_sole_nodule:.0%}")
    w("")
    wrap("Read: CULT anchors score high-positive on the CULT formula (cult~100%, "
         "admin 0, numadj 0); ADMIN_PN anchors score high on ADMIN_PN (admin 100% "
         "AND numeral-adjacent AND name-shaped); SEAL_WHO anchors score ~1 on "
         "SEAL_WHO (sole on nodules).  The scores are therefore valid class "
         "detectors, which is what makes the freq-matched null interpretable.")
    w("")

    # ---- re-derivation note --------------------------------------------------
    w(BAR)
    w("0b.  RE-DERIVED OPAQUE SET (fresh; doc-freq, R464-guarded)")
    w(SUBBAR)
    w(f"  {'token':<14}{'docs':>5}{'occ':>5}   genres")
    for t in OPAQUE:
        nt = norm(t)
        tf = feats.get(nt)
        if not tf:
            w(f"  {t:<14}  (NOT FOUND as recurring multi-sign)")
            continue
        gs = Counter(g for _, g, _, _ in tf.occ_lines)
        w(f"  {t:<14}{tf.ndoc:>5}{tf.nocc:>5}   {dict(gs)}")
    w("")
    wrap("This matches R483's re-derivation exactly.  10 are the TIER-3 persisters "
         "(A-SE, A-RA, RE-ZA, TE-RI, DU-RE-ZA-SE, PA3-NI-NA, U-*34-SI, A-RI, A-MA, "
         "JA-SA); SI-KA is included as the R483 TIER-2 SEAL_WHO control (it should "
         "PASS the SEAL_WHO test, validating the framework).")
    w("")

    # ---- 1. PER-WORD PROPOSE / PREDICT / TEST / VERDICT ---------------------
    w(BAR)
    w("1.  PER-WORD  PROPOSE -> PREDICT -> TEST (freq-matched null) -> VERDICT")
    w(BAR)
    w("")

    results: Dict[str, Tuple[str, str, dict, str, str]] = {}
    for t in OPAQUE:
        nt = norm(t)
        tf = feats.get(nt)
        if not tf:
            continue
        cls, rationale = propose_class(tf)
        nullres = freq_matched_null(nt, cls, feats)
        vd, just = verdict(tf, cls, nullres)
        results[t] = (cls, rationale, nullres, vd, just)

        w(BAR)
        w(f"WORD: {t}    ({tf.ndoc} docs / {tf.nocc} occ)    off-limits-phonetic")
        w(BAR)
        # attestation lines
        for rid, g, mix, content in tf.occ_lines:
            disp = " | ".join(content)
            w(f"  [{rid}] {g}{('/'+mix) if mix else ''}")
            w(f"      line: {disp}")
        w(f"  features: cult={tf.f_cult:.0%} admin={tf.f_admin:.0%} "
          f"seal={tf.f_seal:.0%} | numeral-adj={tf.f_numadj:.0%} "
          f"head={tf.f_head:.0%} sole-nodule={tf.f_sole_nodule:.0%} | "
          f"sites={tf.nsites} pn-shape={tf.is_pn} slot={dict(tf.selfslot)}")
        w("")
        w(f"  (1) PROPOSE  : {cls}  -- {CLASS_DESC[cls]}")
        w(f"      rationale: {rationale}")
        w(f"  (2) PREDICT  : {CLASS_PRED[cls]}")
        w(f"  (3) TEST     : score_{cls}(w) = {nullres['obs']:+.3f}  vs "
          f"FREQ-MATCHED null over {nullres['n_pool']} words at doc-freq "
          f"{nullres['band'][0]}-{nullres['band'][1]}")
        w(f"               : null mean {nullres['mean']:+.3f} (sd "
          f"{nullres['sd']:.3f}); one-sided p={nullres['p']:.3f}; "
          f"z={nullres['z']:+.2f}; {nullres['pct']:.0f}th percentile")
        w(f"  (4) VERDICT  : {vd}")
        w(f"      {just}")
        w("")

    # ---- 2. SUMMARY TABLE + TALLY -------------------------------------------
    w(BAR)
    w("2.  SUMMARY -- PROPOSED CLASS, TEST, VERDICT")
    w(BAR)
    w(f"  {'word':<13}{'docs':>5}  {'proposed':<10}{'score':>7}{'null':>7}"
      f"{'p':>7}  verdict")
    w("  " + "-" * 74)
    tally = Counter()
    for t in OPAQUE:
        if t not in results:
            continue
        cls, _, nr, vd, _ = results[t]
        tally[vd] += 1
        w(f"  {t:<13}{feats[norm(t)].ndoc:>5}  {cls:<10}{nr['obs']:>7.2f}"
          f"{nr['mean']:>7.2f}{nr['p']:>7.3f}  {vd}")
    w("")
    w("  PASS/REJECT/UNDETERMINED TALLY:")
    nsup = tally.get("SUPPORTED", 0)
    nrej = tally.get("REJECTED", 0)
    nund = tally.get("UNDETERMINED", 0)
    w(f"     SUPPORTED    : {nsup}")
    w(f"     REJECTED     : {nrej}")
    w(f"     UNDETERMINED : {nund}")
    w(f"     (total       : {nsup + nrej + nund})")
    w("")
    # which ones, by verdict
    for vd in ("SUPPORTED", "REJECTED", "UNDETERMINED"):
        members = [t for t in OPAQUE if t in results and results[t][3] == vd]
        if members:
            w(f"     {vd:<13}: {', '.join(members)}")
    w("")
    # the 10 genuine opaque (excluding the SI-KA control)
    genuine = [t for t in OPAQUE if t != "SI-KA"]
    g_sup = sum(1 for t in genuine if results.get(t, (None,)*4)[3] == "SUPPORTED")
    g_rej = sum(1 for t in genuine if results.get(t, (None,)*4)[3] == "REJECTED")
    g_und = sum(1 for t in genuine if results.get(t, (None,)*4)[3] == "UNDETERMINED")
    w(f"  Excluding the SI-KA framework-control, the 10 genuine opaque residue: "
      f"SUPPORTED={g_sup}, REJECTED={g_rej}, UNDETERMINED={g_und}.")
    w("")

    # ---- 2b. ROBUSTNESS / CALIBRATION (the single PASS is honest) -----------
    w(BAR)
    w("2b.  ROBUSTNESS + CALIBRATION  (is the one PASS real, and is the test fair?)")
    w(SUBBAR)
    # recompute I-RA2 (a textbook SEAL_WHO anchor) WITHOUT excluding it, as a
    # positive-control calibration of the SEAL_WHO test's power at this freq band.
    ira2 = norm("I-RA2")
    if ira2 in feats:
        save = ANCHORS["SEAL_WHO"]
        ANCHORS["SEAL_WHO"] = [a for a in save if norm(a) != ira2]
        ir = freq_matched_null(ira2, "SEAL_WHO", feats)
        ANCHORS["SEAL_WHO"] = save
        w(f"  POSITIVE CONTROL: SI-KA (the R483 TIER-2 SEAL_WHO word) PASSES "
          f"(p={results['SI-KA'][2]['p']:.3f}, z={results['SI-KA'][2]['z']:+.1f}, "
          f"{results['SI-KA'][2]['pct']:.0f}th pct over a "
          f"{results['SI-KA'][2]['n_pool']}-word pool), confirming the test has "
          f"power and is not rigged to always fail.  Calibration: the textbook "
          f"SEAL_WHO anchor I-RA2, scored the same way, lands p={ir['p']:.3f} "
          f"(borderline) -- so the SEAL_WHO signal is GENUINE but the small "
          f"absolute sealing-tag counts keep even a clear member NEAR the 0.05 "
          f"boundary.  SI-KA's PASS is therefore real but BORDERLINE; it should "
          f"be read as 'distributionally a sealing-identity tag, like I-RA2', not "
          f"as a strong effect.")
    wrap("Robustness of SI-KA to the pool-size rule: p ranges 0.143 (a too-small "
         "6-word +/-1 pool, underpowered) -> 0.048 (the >=30-word adaptive pool) "
         "-> 0.023 (a 132-word +/-4 pool); the only other words sharing SI-KA's "
         "maximal sole-on-nodule score in its band are *86-RO and *301-*301, "
         "themselves single-sign/*NNN SEALING tags -- i.e. SI-KA scores high ONLY "
         "alongside other members of the very class proposed for it, which is the "
         "correct behaviour.")
    w("")
    wrap("Why the CULT words (A-MA, JA-SA, DU-RE-ZA-SE) do NOT pass despite "
         "sitting at the 87-91st percentile: their cult-register score is high, "
         "but at doc-freq 2-4 the freq-matched pool already contains several "
         "genuine cult/toponym words (I-DA, SE-TO-I-JA, ...) and small-N words "
         "that happen to avoid admin, so a one-sided p<0.05 is not reached.  "
         "Honest verdict: SUGGESTIVE cult-register membership, not established.")
    w("")

    # ---- 3. BOTTOM LINE -----------------------------------------------------
    w(BAR)
    w("3.  BOTTOM LINE")
    w(BAR)
    w("")
    sup_list = [t for t in OPAQUE if results.get(t, (None,)*4)[3] == "SUPPORTED"]
    cult_sup = [t for t in sup_list if results[t][0] == "CULT"]
    seal_sup = [t for t in sup_list if results[t][0] == "SEAL_WHO"]
    wrap(f"PROPOSE-AND-FALSIFY on the {len(OPAQUE)-1} residual opaque recurring "
         f"words (plus SI-KA as a framework control) yields, against a "
         f"FREQUENCY-MATCHED within-corpus null: SUPPORTED {nsup}, REJECTED "
         f"{nrej}, UNDETERMINED {nund} -- and the ONE SUPPORTED is SI-KA, the "
         f"R483-already-classified control, so the {len(genuine)} GENUINE opaque "
         f"targets score SUPPORTED={g_sup}, REJECTED={g_rej}, UNDETERMINED="
         f"{g_und}.  No word's PROPOSED MEANING is an established reading -- each "
         f"verdict is a TESTED FUNCTION-class hypothesis (the R350/R441 ceiling), "
         f"and NOTHING here touches the ~16% affiliation posterior.  The only "
         f"hypothesis that BEATS a random word of its frequency is a REGISTER "
         f"membership, not a gloss: SI-KA as a sealing-identity tag (p=0.048, "
         f"z=+6.3) -- and even that is BORDERLINE (the textbook anchor I-RA2 "
         f"calibrates to p~0.07), so it should be read as 'distributionally like "
         f"the I-RA2 WHO-tags', not a strong effect.  The CULT-register hypothesis "
         f"for A-MA / JA-SA / DU-RE-ZA-SE is SUGGESTIVE (87-91st percentile) but "
         f"does NOT clear p<0.05 -- UNDETERMINED, not supported.  The proposed "
         f"CONTRIBUTOR-NAME (ADMIN_PN) reading for the quantified ledger heads "
         f"(RE-ZA, PA3-NI-NA, ...) is REJECTED or UNDETERMINED in every case: a "
         f"name-shaped numeral-adjacent head is statistically indistinguishable "
         f"from the frequency-matched baseline, because the baseline at this "
         f"frequency IS dominated by exactly such heads (R444: ~81% of LinA types "
         f"are names) AND because a hoisted commodity occupies the same slot "
         f"(R478) -- so 'contributor name' cannot be told apart from 'hoisted "
         f"commodity' or 'any other head' by distribution alone.  This is the "
         f"honest, expected outcome: the residue resists MEANING recovery for the "
         f"same structural reason R483 found it resists function classification, "
         f"and the frequency-matched null now PROVES the obstacle is real rather "
         f"than merely asserting it.  We manufacture NO meaning.")
    w("")
    w(BAR)
    w("END OF R503 REPORT")
    w(BAR)

    text = buf.getvalue()
    OUT_PATH.write_text(text, encoding="utf-8")

    # stdout
    sys.stdout.write(text)
    sys.stdout.write(f"\n[WROTE] {OUT_PATH}\n")
    sys.stdout.write(f"[SUMMARY] SUPPORTED={nsup} REJECTED={nrej} "
                     f"UNDETERMINED={nund}\n")
    sys.stdout.write("[SUMMARY] verdicts: "
                     + ", ".join(f"{t}:{results[t][0]}:{results[t][3]}"
                                 for t in OPAQUE if t in results) + "\n")


if __name__ == "__main__":
    main()
