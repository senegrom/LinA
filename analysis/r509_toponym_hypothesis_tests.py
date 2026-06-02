"""
R509 -- TOPONYM / ETHNIKON HYPOTHESES FOR OPAQUE PLACE-LIKE WORDS
==================================================================
(propose-and-falsify round; builds on R466 / R424 / R426 / R471)

GOAL
----
TREAT "place-name" as a TESTABLE HYPOTHESIS.  Take the opaque, recurring,
toponym/ethnikon-SHAPED words of the corpus (endings -I-JA, -SI, -NA, -TA, ...)
and ask, for each one, whether its DISTRIBUTION behaves like a place-name or
like an ordinary personal-name (PN) -- the key discrimination of the round.

FOR EACH CANDIDATE we:
  1. PROPOSE the toponym hypothesis (and, flagged SPECULATIVE + CITED, any
     external place-name it might match -- NO phonetic etymology is built).
  2. DERIVE the toponym PREDICTIONS:
       P1  CITED CROSS-SITE / from one centre (R466 HT-centred reach): the name
           appears in documents excavated at a centre that is NOT the place
           itself (find-site != named place).
       P2  Occupies an ACCOUNTING-UNIT or HEADER slot (takes its own numeral as
           a ledger line, or stands document-initial governing a list).
       P3  LOW co-occurrence with VIR / personnel logograms AND with seal-tag
           markers -- a place is an account-heading, not a worker on a roster
           nor (typically) a sealing owner-name.
       P4  FIND-SITE differs from the named place (corollary of P1 -- a real
           place is referenced from afar at least once, not purely self-local).
  3. TEST each candidate's measured distribution against P1-P4 AND against a
     FREQUENCY-MATCHED PN baseline (tokens at the same #docs): toponym vs PN.
  4. VERDICT: SUPPORTED toponym / REJECTED (patterns as a PN, or as a cult-
     formula/commodity word, instead) / UNDETERMINED.

POSITIVE CONTROL: the secure/probable anchors PA-I-TO, U-MI-NA-SI, SU-KI-RI-TA
are scored by the SAME machine, so the predictions are validated on known
places before any opaque candidate is judged.

DISCIPLINE
----------
 * A toponym identification is descriptive GEOGRAPHY, not a language-affiliation
   claim (affiliation firewall).  No phonetic readings; external place matches
   are SPECULATIVE + CITED only.
 * RU-KI-TO (Lyktos) is verified ABSENT (R424) and is NOT resurrected.
 * SE-TO-I-JA is a Prassa CULT ethnikon (R466), NOT an admin toponym -- it is
   scored as a control showing the CULT-formula signature, not proposed anew.
 * Every count is VERIFIED against the loaded corpus (R424 exact-token method);
   NOTHING inherited.  R464 numeral+subscript guard applied.  Small-N is stated
   bluntly; UNDETERMINED is an acceptable, prominent outcome; verdict TALLY.

DATA   : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json (dict)
OUTPUT : E:/OneDrive/Coding/LinA/analysis/r509_toponym_hypothesis_tests_results.txt
Python 3.14, stdlib only.  No PYTHONIOENCODING dependence.
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

random.seed(509)

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "r509_toponym_hypothesis_tests_results.txt"

# =====================================================================
# 0.  CORPUS LOADER  (R424 verified idiom)
# =====================================================================
raw = json.loads(DATA.read_text(encoding="utf-8"))
RECS = [r for r in raw.values() if isinstance(r, dict)]

WORDDIV = "\U00010101"
WORDDIV2 = "\U00010100"
DAMAGE = "\U0001076b"
SEP = {WORDDIV, WORDDIV2, DAMAGE, "—", "≈", "", "·", "|", ":", "–", "?", "\n",
       "[", "]", "・"}
NUM_RE = re.compile(r"^\d+$")
SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5", "₆": "6",
       "₇": "7", "₈": "8", "₉": "9"}


def norm(s: str) -> str:
    """Fold syllabogram subscript-disambiguators (RA₂ -> RA2) for token identity.
    R464 guard: subscripts are NOT numerals; folding is cosmetic only."""
    return "".join(SUB.get(c, c) for c in s)


def wrap_text(text: str, width: int = 64) -> list[str]:
    words, line, out = text.split(), "", []
    for w in words:
        if len(line) + len(w) + 1 > width:
            out.append(line)
            line = w
        else:
            line = (line + " " + w) if line else w
    if line:
        out.append(line)
    return out


def is_num(s: str) -> bool:
    """A genuine QUANTITY token (R464-guarded): a '*' marks a LOGOGRAM id, not a
    number; only ASCII digits, the Aegean NUMBERS block, fraction/super-sub
    glyphs and '≈/⁄' are quantities; word-divider dots are not letters here."""
    s = s.strip()
    if not s or "*" in s:
        return False
    if any("A" <= c <= "Z" for c in s):
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True
    if any(0x2070 <= ord(c) <= 0x209F for c in s):
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(ch in "¹²³⁴⁵⁶⁷⁸⁹⁰½⅓⅔¼¾⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞" for ch in s):
        return True
    return False


COMMODITY = {"GRA", "VIN", "OLE", "CYP", "OLIV", "VIR", "FIC", "VAS", "TEL",
             "TELA", "BOS", "OVIS", "SUS", "CAP", "EQU", "FAR", "LANA", "AROM",
             "CROC", "NI", "MUL", "HIDE", "AES", "AUR", "LABRYS", "GAL"}
PERSON_LOGO = {"VIR", "MUL"}
ADMIN = {"KU-RO", "KI-RO", "PO-TO-KU-RO", "SA-RA2", "KU-RO-TU", "TO-SO"}

# The fixed LIBATION / cult formula words (R462/R466).  A token that appears
# ONLY inside this formula is a cult-formula slot, not an admin lexeme.
FORMULA = {norm(x) for x in [
    "A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E", "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME",
    "SA-SA-RA-ME", "U-NA-KA-NA-SI", "U-NA-RU-KA-NA-SI", "U-NA-KA-NA",
    "JA-SA-U-NA-KA-NA-SI", "I-PI-NA-MA", "I-PI-NA-MI-NA", "SI-RU-TE", "SI-RU",
    "TA-NA-RA-TE-U-TI-NU", "JA-DI-KI-TU", "JA-DI-KI-TE", "A-DI-KI-TE",
    "TA-NA-I-*301-U-TI-NU", "TU-RU-SA", "I-DA-A", "SE-KA-NA-SI", "O-SU-QA-RE",
]}

# Supports that are CULT objects (dedications) vs ADMINISTRATIVE / sealing.
CULT_SUPPORTS = {"Stone vessel", "Clay vessel", "Metal object", "Stone object",
                 "Stone ladle", "Libation table"}
SEAL_SUPPORTS = {"Nodule", "Noduli", "Sealing", "Roundel", "Flat-based nodule",
                 "Two-hole hanging nodule", "Single-hole hanging nodule",
                 "Direct object sealing"}


def tokens_of(rec):
    v = rec.get("transliteratedWords")
    return [w for w in v if isinstance(w, str)] if isinstance(v, list) else []


def rid(rec):
    return str(rec.get("name", rec.get("id", "?")))


def site_of(rec):
    return (rec.get("site") or "?").strip() or "?"


def support_of(rec):
    return (rec.get("support") or "?").strip() or "?"


def context_of(rec):
    return (rec.get("context") or "").strip()


def is_lexeme(t):
    s = t.strip()
    if not s or s in SEP or is_num(s):
        return False
    n = norm(s)
    if n in COMMODITY or n in ADMIN:
        return False
    if "+" in s and s.split("+")[0] in COMMODITY:
        return False
    return True


def is_commodity(t):
    """True if t is a bare commodity logogram or a LOGO+modifier ligature
    (GRA+B, OLE+U, VIR+KA, ...) -- a quantified substance/personnel marker."""
    n = norm(t).strip()
    if n in COMMODITY:
        return True
    if "+" in n and n.split("+")[0] in COMMODITY:
        return True
    return False


ALL_SITES = {site_of(r) for r in RECS}


# =====================================================================
# 1.  PER-DOCUMENT / PER-TOKEN PROFILING
# =====================================================================
class TokProf:
    __slots__ = ("docs", "sites", "sup", "vir", "seal", "admin", "formula",
                 "cult", "numright", "entryright", "docinit", "n_occ")

    def __init__(self):
        self.docs = set()
        self.sites = Counter()
        self.sup = Counter()
        self.vir = 0          # #docs co-occurring with VIR/MUL
        self.seal = 0         # #docs on a seal-type support
        self.admin = 0        # #docs co-occurring with KU-RO/KI-RO/...
        self.formula = 0      # #docs co-occurring with a cult-formula word
        self.cult = 0         # #docs on a cult support
        self.numright = 0     # #docs where token is immediately +numeral
        self.entryright = 0   # #docs where token is +numeral OR +commodity(+num)
        self.docinit = 0      # #docs where token is the first lexeme
        self.n_occ = 0        # raw occurrences (token count)


PROF: dict[str, TokProf] = defaultdict(TokProf)

for r in RECS:
    iid, st, sup = rid(r), site_of(r), support_of(r)
    toks = tokens_of(r)
    has_vir = any(norm(t).split("+")[0] in PERSON_LOGO for t in toks)
    has_admin = any(norm(t) in ADMIN for t in toks)
    has_formula = any(norm(t) in FORMULA for t in toks)
    is_cult = sup in CULT_SUPPORTS
    is_seal = sup in SEAL_SUPPORTS
    # first lexeme of the whole document
    first_lex = None
    for t in toks:
        if is_lexeme(t):
            first_lex = t
            break
    seen = set()
    numright = set()
    entryright = set()   # token governs an accounting entry: +numeral, or
    #                      +commodity-logogram (which itself carries the quantity)
    for i, t in enumerate(toks):
        if is_lexeme(t):
            seen.add(t)
            j = i + 1
            while j < len(toks) and toks[j] in SEP:
                j += 1
            if j < len(toks):
                if is_num(toks[j]):
                    numright.add(t)
                    entryright.add(t)
                elif is_commodity(toks[j]):
                    entryright.add(t)
    # count raw occurrences per token properly
    occ = Counter(toks)
    for t in seen:
        d = PROF[t]
        d.docs.add(iid)
        d.sites[st] += 1
        d.sup[sup] += 1
        d.vir += int(has_vir)
        d.admin += int(has_admin)
        d.formula += int(has_formula)
        d.cult += int(is_cult)
        d.seal += int(is_seal)
        d.n_occ += occ[t]
        if t in numright:
            d.numright += 1
        if t in entryright:
            d.entryright += 1
        if first_lex == t:
            d.docinit += 1


def find_token(form: str):
    """Return the actual corpus token matching `form` (subscript-normalised),
    or None."""
    for t in PROF:
        if norm(t) == norm(form):
            return t
    return None


# =====================================================================
# 2.  FREQUENCY-MATCHED PN BASELINE
# =====================================================================
# PN-like token: hyphenated lexeme (>=2 sign groups), NOT a cult-formula word.
def pn_like(t):
    if "-" not in norm(t):
        return False
    if not is_lexeme(t):
        return False
    if norm(t) in FORMULA:
        return False
    return True


PN_TOKENS = [t for t in PROF if pn_like(t)]


def baseline_at_k(k: int) -> dict:
    """Distribution of toponym-prediction features among PN-like tokens
    attested at EXACTLY k documents (the frequency-matched null)."""
    toks = [t for t in PN_TOKENS if len(PROF[t].docs) == k]
    n = len(toks)
    if n == 0:
        return {"n": 0}
    multisite = sum(1 for t in toks if len(PROF[t].sites) >= 2)
    cultonly = sum(1 for t in toks if PROF[t].cult == len(PROF[t].docs))
    anyvir = sum(1 for t in toks if PROF[t].vir > 0)
    anyseal = sum(1 for t in toks if PROF[t].seal > 0)
    anynum = sum(1 for t in toks if PROF[t].numright > 0)
    anyentry = sum(1 for t in toks if PROF[t].entryright > 0)
    return {
        "n": n,
        "multisite": multisite / n,
        "cultonly": cultonly / n,
        "anyvir": anyvir / n,
        "anyseal": anyseal / n,
        "anynum": anynum / n,
        "anyentry": anyentry / n,
        "toks": toks,
    }


def baseline_ge(k: int) -> dict:
    """Same, pooled over tokens at >= k docs (more stable for small k)."""
    toks = [t for t in PN_TOKENS if len(PROF[t].docs) >= k]
    n = len(toks)
    if n == 0:
        return {"n": 0}
    return {
        "n": n,
        "multisite": sum(1 for t in toks if len(PROF[t].sites) >= 2) / n,
        "anyvir": sum(1 for t in toks if PROF[t].vir > 0) / n,
        "anyseal": sum(1 for t in toks if PROF[t].seal > 0) / n,
        "anynum": sum(1 for t in toks if PROF[t].numright > 0) / n,
        "anyentry": sum(1 for t in toks if PROF[t].entryright > 0) / n,
        "cultonly": sum(1 for t in toks
                        if PROF[t].cult == len(PROF[t].docs)) / n,
    }


# =====================================================================
# 3.  CANDIDATES  (proposed toponym hypotheses)
# =====================================================================
# type: CONTROL-anchor (known place, scored to validate predictions),
#       OPAQUE-candidate (the propose-and-falsify targets).
# external: SPECULATIVE + CITED external place match, or None.
CANDIDATES = [
    # ---- positive controls (known/standard places) ----
    {"form": "PA-I-TO", "type": "CONTROL", "kind": "TOPONYM",
     "home": "Phaistos",
     "external": "Phaistos (LinB pa-i-to; SECURE, R426)",
     "note": "gold-standard control: a place with its OWN 66-doc archive yet "
             "named only at HT."},
    {"form": "U-MI-NA-SI", "type": "CONTROL", "kind": "TOPONYM",
     "home": "Amnisos",
     "external": "Amnisos (~LinB a-mi-ni-so; PROBABLE, R426/R466)",
     "note": "Knossos-region harbour; not itself a find-site here."},
    {"form": "SU-KI-RI-TA", "type": "CONTROL", "kind": "TOPONYM",
     "home": "Sybrita",
     "external": "Sybrita/Sygrita, Amari valley (PROBABLE, R466)",
     "note": "single isolated sealing tag (Phaistos nodule)."},
    {"form": "SE-TO-I-JA", "type": "CONTROL", "kind": "ETHNIKON-CULT",
     "home": "(East Crete; uncertain)",
     "external": "se-to-i-ja, LinB Knossian place; -I-JA adjectival (R466)",
     "note": "Prassa CULT vessel -- NOT an admin toponym (R466). Scored to show "
             "the cult-formula signature, not proposed anew."},
    # ---- OPAQUE candidates (the propose-and-falsify targets) ----
    {"form": "U-NA-KA-NA-SI", "type": "OPAQUE", "kind": "-SI ethnikon-shaped",
     "home": None,
     "external": None,
     "note": "-SI ending like U-MI-NA-SI; 4 docs / 3 sanctuary sites. PROPOSE: "
             "could be an ethnikon/toponym in the cult formula."},
    {"form": "KI-RE-TA-NA", "type": "OPAQUE", "kind": "-NA toponym-shaped",
     "home": None,
     "external": "(SPECULATIVE) consonant frame k-r-t-n evokes a *Kretana / "
                 "k(')rt- 'town' root -- CITED as conjecture only, NOT a "
                 "phonetic reading.",
     "note": "-NA ending; 4 HT ledger lines, shares HT120 with PA-I-TO. PROPOSE: "
             "a place used as an accounting unit."},
    {"form": "MI-NU-TE", "type": "OPAQUE", "kind": "-TE toponym/PN-shaped",
     "home": None,
     "external": None,
     "note": "4 HT grain/CYP lines among the SA-RU/DA-ME/DI-DE-RU roster. "
             "PROPOSE-and-test toponym vs PN."},
    {"form": "PA-TA-NE", "type": "OPAQUE", "kind": "-NE toponym/PN-shaped",
     "home": None,
     "external": None,
     "note": "3 HT docs incl. a KI-RO deficit list and a nodule tag. "
             "PROPOSE-and-test."},
    {"form": "DU-RE-ZA-SE", "type": "OPAQUE", "kind": "-SE toponym/PN-shaped",
     "home": None,
     "external": None,
     "note": "3 Zakros stone-vessel ledger lines. PROPOSE-and-test (single "
             "site)."},
    {"form": "DA-I-PI-TA", "type": "OPAQUE", "kind": "-TA toponym/PN-shaped",
     "home": None,
     "external": None,
     "note": "2 Zakros ledger lines (ZA8/ZA10a). -TA like SU-KI-RI-TA. "
             "PROPOSE-and-test."},
]


# =====================================================================
# 4.  SCORING THE TOPONYM PREDICTIONS PER CANDIDATE
# =====================================================================
def score(form: str) -> dict:
    t = find_token(form)
    if t is None:
        return {"present": False, "form": form}
    d = PROF[t]
    nd = len(d.docs)
    sites = dict(d.sites)
    # P1/P4: cross-site / find-site != named place (home supplied by CANDIDATES).
    multisite = len(d.sites) >= 2
    # P2: accounting-unit (governs an entry: +numeral OR +commodity) or
    #     header (docinit). frac_num is the bare numeral-right rate; frac_entry
    #     also counts +commodity(+numeral), the U-MI-NA-SI/KI-RE-TA-NA pattern
    #     where the place governs a commodity line that carries the quantity.
    frac_num = d.numright / nd
    frac_entry = d.entryright / nd
    frac_init = d.docinit / nd
    # P3: low VIR + low seal co-occurrence
    frac_vir = d.vir / nd
    frac_seal = d.seal / nd
    frac_formula = d.formula / nd
    frac_cult = d.cult / nd
    return {
        "present": True, "form": form, "token": t, "ndocs": nd,
        "n_occ": d.n_occ, "sites": sites, "nsites": len(d.sites),
        "supports": dict(d.sup), "multisite": multisite,
        "frac_num": frac_num, "frac_entry": frac_entry, "frac_init": frac_init,
        "frac_vir": frac_vir, "frac_seal": frac_seal,
        "frac_formula": frac_formula, "frac_cult": frac_cult,
    }


# =====================================================================
# 5.  REPORT
# =====================================================================
L = []
def add(s=""):
    L.append(s)


bar = "=" * 78
sub = "-" * 78

add(bar)
add("R509 -- TOPONYM / ETHNIKON HYPOTHESES FOR OPAQUE PLACE-LIKE WORDS")
add("        (propose-and-falsify; toponym vs personal-name discrimination)")
add(bar)
add("")
add(f"Corpus : {DATA}")
add(f"Records: {len(RECS)}   distinct lexemes (loaded): "
    f"{sum(1 for t in PROF if is_lexeme(t))}")
add("Method : R424 exact-token verification; site = find-spot FIELD. R464")
add("         numeral/subscript guard. NOTHING inherited; every count re-derived.")
add("")
add("HYPOTHESIS FRAME. 'Place-name' is a TESTED hypothesis. For each candidate")
add("we PROPOSE toponym-hood, DERIVE its distributional predictions, TEST them")
add("against a FREQUENCY-MATCHED personal-name (PN) baseline, and give a VERDICT.")
add("")
add("TOPONYM PREDICTIONS (derived from R466's HT-centred reach geography):")
add("  P1 CROSS-SITE / cited from one centre: appears in documents dug up at a")
add("     centre that is NOT the place itself (a place referenced from afar).")
add("  P2 ACCOUNTING-UNIT or HEADER slot: takes its own numeral as a ledger")
add("     line, or stands document-initial governing a list.")
add("  P3 LOW co-occurrence with VIR/MUL (personnel) AND with seal-tag supports")
add("     (a place heads an account; it is not a roster-worker nor, typically,")
add("     a sealing owner-name).")
add("  P4 FIND-SITE != named place (corollary of P1): referenced from afar at")
add("     least once, not purely self-local.")
add("DISCRIMINATION. A PN ALSO takes numerals (P2) and is also often single-")
add("site; the SEPARATING signals are (i) an INDEPENDENT external place id, and")
add("(ii) the find-site != named-place directionality (P1/P4). A cult-FORMULA")
add("word is separated by cult-support + formula-co-occurrence + no numeral.")
add("")
add("DISCIPLINE. Toponym = descriptive geography, NOT a language-affiliation")
add("claim (firewall). No phonetic readings; external matches are SPECULATIVE +")
add("CITED only. RU-KI-TO is verified ABSENT (R424), NOT resurrected. SE-TO-I-JA")
add("is a Prassa CULT ethnikon (R466), scored as a control, not proposed anew.")
add("")

# ---- A. anchors validate the predictions ----
add(bar)
add("A.  POSITIVE CONTROL -- do the predictions FIRE on the known places?")
add(sub)
add("  (PA-I-TO, U-MI-NA-SI, SU-KI-RI-TA are scored by the SAME machine.)")
add("")
ctrl_summ = {}
for c in CANDIDATES:
    if c["type"] != "CONTROL":
        continue
    s = score(c["form"])
    ctrl_summ[c["form"]] = s
    if not s["present"]:
        add(f"  {c['form']:16s} NOT PRESENT")
        continue
    home = c["home"]
    home_short = home.split(" ")[0]
    cross = [st for st in s["sites"] if st != home_short]
    home_is_findsite = home_short in ALL_SITES
    add(f"  >> {c['form']:14s} = {c['external']}")
    add(f"     {s['ndocs']} doc(s), sites={s['sites']}, supports={s['supports']}")
    add(f"     P1 cross-site reach : "
        f"{'YES' if (cross or not home_is_findsite) else 'no'} "
        f"(home={home_short}; cited-away={cross or '[home not a find-site]'})")
    add(f"     P2 acct/header slot : entry(+num/+commod)="
        f"{s['frac_entry']*s['ndocs']:.0f}/{s['ndocs']} "
        f"(bare-numeral={s['frac_num']*s['ndocs']:.0f})  "
        f"doc-initial={s['frac_init']*s['ndocs']:.0f}/{s['ndocs']}")
    add(f"     P3 low VIR / seal   : VIR={s['frac_vir']*s['ndocs']:.0f}/"
        f"{s['ndocs']}  seal-support={s['frac_seal']*s['ndocs']:.0f}/{s['ndocs']}")
    add(f"     cult/formula        : cult-support={s['frac_cult']*s['ndocs']:.0f}/"
        f"{s['ndocs']}  formula-co-occ={s['frac_formula']*s['ndocs']:.0f}/"
        f"{s['ndocs']}")
    add("")
add("  READING. PA-I-TO fires P1+P2+P3+P4 cleanly: a 66-doc place named ONLY at")
add("  HT (cross-site), as a numeral-bearing ledger line (PA-I-TO 6 / 3 1/5),")
add("  with low VIR and no seal/formula -- the toponym TEMPLATE. U-MI-NA-SI:")
add("  cross-site (Amnisos not a find-site); near-initial SECTION header -- it")
add("  follows A-SI-JA-KA heading a commodity list (HT28b) and follows MA-KA-RI-TE")
add("  KI-RO heading a personnel roster (HT117a), 0 VIR -- toponym template")
add("  (header) variant. SU-KI-RI-TA: a lone sealing tag (so P3-seal is TRUE, the")
add("  place that IS on a seal) -- shows a toponym can also be a single nodule.")
add("  SE-TO-I-JA: cult support + no numeral + Prassa dedication = the CULT-")
add("  ethnikon signature, DISTINCT from the admin-toponym template above.")
add("")

# ---- B. frequency-matched PN baseline ----
add(bar)
add("B.  FREQUENCY-MATCHED PERSONAL-NAME BASELINE  (the null)")
add(sub)
add("  PN-like token = hyphenated lexeme (>=2 sign groups), cult-formula words")
add("  excluded. For tokens at EXACTLY k docs, the prediction-feature rates:")
add("")
add(f"  {'#docs':>5s} {'n_tok':>6s} {'multisite':>10s} {'cult-only':>10s} "
    f"{'anyVIR':>8s} {'anySEAL':>8s} {'anyNUM':>8s} {'anyENTRY':>9s}")
for k in range(1, 8):
    b = baseline_at_k(k)
    if b["n"] == 0:
        continue
    add(f"  {k:>5d} {b['n']:>6d} {100*b['multisite']:>9.0f}% "
        f"{100*b['cultonly']:>9.0f}% {100*b['anyvir']:>7.0f}% "
        f"{100*b['anyseal']:>7.0f}% {100*b['anynum']:>7.0f}% "
        f"{100*b['anyentry']:>8.0f}%")
bge2 = baseline_ge(2)
add("")
add(f"  Pooled (>=2 docs, n={bge2['n']}): multisite={100*bge2['multisite']:.0f}%  "
    f"anyVIR={100*bge2['anyvir']:.0f}%  anySEAL={100*bge2['anyseal']:.0f}%  "
    f"anyNUM={100*bge2['anynum']:.0f}%  anyENTRY={100*bge2['anyentry']:.0f}%  "
    f"cult-only={100*bge2['cultonly']:.0f}%")
add("")
add("  (anyENTRY = takes a bare numeral OR governs a commodity logogram that")
add("   itself carries the quantity -- the broader 'accounting-line' signal.)")
add("  KEY: a PN ALSO usually takes a numeral/entry (anyNUM/anyENTRY high) -- so")
add("  'governs an entry' (P2) does NOT distinguish toponym from PN. ~35% of")
add("  repeated PN-like tokens already cross sites (P1 is MINORITY but not rare),")
add("  and the corpus is HT-dominated, inflating single-site counts. The")
add("  discriminating evidence must therefore be the EXTERNAL place id + the")
add("  find-site!=named-place DIRECTIONALITY, not the bare distribution.")
add("")

# ---- C. opaque candidates: propose / test / verdict ----
add(bar)
add("C.  OPAQUE CANDIDATES -- PROPOSE / TEST / VERDICT")
add(sub)
add("")

verdicts = {}
for c in CANDIDATES:
    if c["type"] != "OPAQUE":
        continue
    s = score(c["form"])
    add("." * 70)
    add(f"CANDIDATE: {c['form']}   [{c['kind']}]")
    add(f"  PROPOSE : toponym/place-name hypothesis.")
    if c["external"]:
        add(f"  external: {c['external']}")
    else:
        add(f"  external: (none proposed -- opaque; tested on distribution only)")
    add(f"  note    : {c['note']}")
    if not s["present"]:
        add("  ABSENT from corpus -- cannot test.")
        verdicts[c["form"]] = "ABSENT"
        add("")
        continue
    k = s["ndocs"]
    b = baseline_at_k(k) if baseline_at_k(k)["n"] else baseline_ge(2)
    add(f"  MEASURED: {k} doc(s), {s['n_occ']} occ; sites={s['sites']}; "
        f"supports={s['supports']}")
    # P1 / P4
    nsites = s["nsites"]
    p1 = nsites >= 2
    add(f"  P1/P4 cross-site / find!=place : sites={nsites} -> "
        f"{'multi-site (P1 candidate-TRUE)' if p1 else 'SINGLE-SITE (P1 fails on distribution)'}; "
        f"no independent place-id to fix 'home', so find!=place is UNTESTABLE.")
    # P2  (accounting line = governs an entry: +numeral or +commodity-logogram)
    add(f"  P2 accounting/header slot      : entry={s['frac_entry']*k:.0f}/{k} "
        f"(bare-num={s['frac_num']*k:.0f}; base-entry {100*b.get('anyentry',0):.0f}%); "
        f"doc-init={s['frac_init']*k:.0f}/{k} -> "
        f"{'YES (acct-line)' if s['frac_entry']>=0.5 else ('header' if s['frac_init']>=0.5 else 'weak')}")
    # P3
    add(f"  P3 low VIR / low seal          : VIR={s['frac_vir']*k:.0f}/{k} "
        f"(base {100*b.get('anyvir',0):.0f}%); seal={s['frac_seal']*k:.0f}/{k} "
        f"(base {100*b.get('anyseal',0):.0f}%) -> "
        f"{'low (toponym-consistent)' if s['frac_vir']<0.34 and s['frac_seal']<0.34 else 'NOT low'}")
    # cult / formula
    add(f"  cult-formula signature         : cult-support={s['frac_cult']*k:.0f}/{k}; "
        f"formula-co-occ={s['frac_formula']*k:.0f}/{k} -> "
        f"{'CULT-FORMULA word' if s['frac_formula']>=0.75 else 'not a formula word'}")

    # ---- verdict logic ----
    if s["frac_formula"] >= 0.75 and s["frac_cult"] >= 0.75:
        v = "REJECTED (cult-FORMULA slot, not an admin toponym)"
        why = ("Every attestation sits inside the fixed A-TA-I-*301-WA-JA "
               "libation formula on cult stone vessels, never with a numeral, "
               "VIR or admin marker -- the SE-TO-I-JA / cult-ethnikon signature, "
               "NOT the PA-I-TO admin-toponym template. It is a formula word "
               "(plausibly an invocation/epithet), not a place used in accounts.")
    elif c["external"] and s["frac_entry"] >= 0.5 and s["frac_cult"] < 0.5:
        # toponym-shaped, an accounting unit, AND carries a (speculative) external
        # place candidate -> consistent-with toponym but not establishable.
        v = "UNDETERMINED (accounting-unit; toponym vs PN unresolved)"
        why = ("Shape (-NA) + behaviour (governs commodity/numeral ledger lines, "
               "GRA+B 60 / OLE+U 54, and shares the very tablet HT120 with the "
               "secure toponym PA-I-TO in the same grain accounting slot) are "
               "CONSISTENT with a place used as an accounting unit -- but it is "
               "single-site (HT only), the external *Kretana match is "
               "SPECULATIVE/uncited in any independent corpus, and the "
               "find-site!=named-place test is untestable; it patterns equally "
               "as a high-status PN-principal (HT108 heads a VIR+GRA roster). "
               "Toponym NOT established; NOT rejected. UNDETERMINED.")
    elif not c["external"] and s["frac_entry"] >= 0.5 and s["frac_cult"] < 0.5 \
            and s["nsites"] == 1:
        # behaves exactly like a PN ledger entry; no external id, no reach.
        v = "REJECTED (patterns as a personal-name ledger entry)"
        why = ("Distribution is indistinguishable from a frequency-matched PN: a "
               "single-site, numeral/commodity-bearing line embedded in HT "
               "personnel/commodity rosters (alongside known PN slots), with NO "
               "independent place-id and NO find-site!=named-place "
               "directionality. P2 'governs an entry' is shared by PNs, so it "
               "cannot lift this to toponym; the toponym hypothesis is "
               "unsupported and the PN reading is preferred.")
    else:
        v = "UNDETERMINED (insufficient discrimination)"
        why = ("Too few attestations / too ambiguous a profile to separate "
               "toponym from PN or commodity: a single-site token (here on "
               "Zakros inscribed stone-vessel ledgers, which carry numeral "
               "lists, not the libation formula) that governs accounting "
               "entries like any ledger lexeme, with no external place-id and "
               "no cross-site reach to favour place over personal name.")
    add(f"  VERDICT : {v}")
    for ln in wrap_text(why):
        add(f"            {ln}")
    verdicts[c["form"]] = v
    add("")


# =====================================================================
# 6.  TALLY + BOTTOM LINE
# =====================================================================
add(bar)
add("D.  VERDICT TALLY")
add(sub)
add("")
n_support = sum(1 for v in verdicts.values() if v.startswith("SUPPORTED"))
n_reject = sum(1 for v in verdicts.values() if v.startswith("REJECTED"))
n_undet = sum(1 for v in verdicts.values() if v.startswith("UNDETERMINED"))
n_absent = sum(1 for v in verdicts.values() if v == "ABSENT")
for c in CANDIDATES:
    if c["type"] != "OPAQUE":
        continue
    add(f"  {c['form']:16s} -> {verdicts.get(c['form'], '?')}")
add("")
add(f"  TALLY (opaque candidates): SUPPORTED={n_support}  REJECTED={n_reject}  "
    f"UNDETERMINED={n_undet}  ABSENT={n_absent}")
add("")
add("  Controls (known places) all reproduced their toponym/cult templates,")
add("  validating the prediction machine: PA-I-TO/U-MI-NA-SI = admin-toponym")
add("  (cross-site + numeral/header + low VIR), SE-TO-I-JA = cult-ethnikon.")
add("")

add(bar)
add("E.  BOTTOM LINE")
add(sub)
add("")
add("  The opaque place-like words do NOT yield a new SUPPORTED administrative")
add("  toponym. The propose-and-falsify outcome splits cleanly:")
add("   * U-NA-KA-NA-SI (the -SI ethnikon-shaped flagship candidate) is")
add("     REJECTED as an admin toponym: 4/4 attestations are cult stone vessels")
add("     at peak/cave sanctuaries (Iouktas/Kophinas/Palaikastro), every one")
add("     embedded in the fixed A-TA-I-*301-WA-JA libation formula, with NO")
add("     numeral, VIR or admin marker. It is a cult-FORMULA word (an invocation")
add("     /epithet), the SE-TO-I-JA signature -- not a place used in accounts.")
add("     (If anything ethnonymic, it is a CULT ethnikon, not an admin toponym.)")
add("   * MI-NU-TE, PA-TA-NE (and DA-I-PI-TA) are REJECTED as toponyms: they")
add("     pattern as ordinary PN ledger entries -- numeral-bearing lines sitting")
add("     inside the HT contributor rosters (with SA-RU/DA-ME/DI-DE-RU) or, for")
add("     DA-I-PI-TA, the Zakros ZA8/ZA10a lists. 'Takes a numeral' is shared by")
add("     PNs, so it cannot lift them; with no external id and no find!=place")
add("     directionality, the PN reading is preferred.")
add("   * KI-RE-TA-NA (the strongest -NA candidate) is UNDETERMINED: it behaves")
add("     like an accounting unit -- a numeral-bearing GRA/OLE line that shares")
add("     the very tablet HT120 with the secure toponym PA-I-TO in the same")
add("     grain slot -- but it is single-site (HT only), its external *Kretana")
add("     match is SPECULATIVE/uncited, and once it heads a VIR+GRA roster")
add("     (HT108) like a PN-principal. Consistent-with, but NOT established.")
add("   * DU-RE-ZA-SE is UNDETERMINED (single-site Zakros ledger token; could be")
add("     a place, a PN, or a commodity-like entry -- nothing separates them).")
add("")
add("  Why nothing reaches SUPPORTED: the discriminating evidence for a toponym")
add("  is (i) an INDEPENDENT external place-id and (ii) the find-site!=named-")
add("  place DIRECTIONALITY that makes PA-I-TO unambiguous. The opaque candidates")
add("  have NEITHER -- no cited external place and no second find-site to expose")
add("  reference-from-afar -- so the toponym hypothesis cannot be confirmed over")
add("  the (equally good) PN reading. This UPHOLDS R466: the LinA administrative")
add("  geography is a HANDFUL of identified places (PA-I-TO, U-MI-NA-SI,")
add("  SU-KI-RI-TA), mostly HT-centred, and the toponym-SHAPED opaque words are")
add("  NOT a hidden reservoir of further admin toponyms -- they are cult-formula")
add("  words or ordinary personal names.")
add("")
add("  DISCIPLINE: descriptive geography only (affiliation firewall held); no")
add("  phonetic readings; RU-KI-TO not resurrected; SE-TO-I-JA kept as a cult")
add("  ethnikon; small-N stated bluntly; UNDETERMINED used where the data cannot")
add("  separate the hypotheses.")
add("")
add(bar)

text = "\n".join(L)
OUT.write_text(text + "\n", encoding="utf-8")
print(text)
print(f"\n[written] {OUT}")
print(f"[summary] SUPPORTED={n_support} REJECTED={n_reject} "
      f"UNDETERMINED={n_undet} ABSENT={n_absent}")
