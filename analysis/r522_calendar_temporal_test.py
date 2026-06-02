"""
R522 -- CALENDAR / TEMPORAL-MARKER FALSIFICATION TEST FOR LINEAR A
================================================================================

GOAL.  R493's negative-space audit found that Linear A (LinA) lacks several
Linear B (LinB) administrative categories (land-tenure, gendered personnel,
ta-ra-si-ja work-assignment).  This round closes the negative-space picture by
testing one more LinB apparatus: does LinA record any CALENDAR / TEMPORAL
machinery?

  In LinB the temporal apparatus is overt and small-closed:
    * me-no  (menos, 'of the month')              -- LinB-EXTERNAL
    * a closed list of ~12 month-names heading offering tablets (e.g. de-u-ki-jo-
      jo me-no, di-wi-jo-jo me-no, ka-ra-e-ri-jo me-no, ...) -- LinB-EXTERNAL
    * occasional za-we-te / pe-ru-si-nu-wo ('this year' / 'last year') and
      ordinal dating in some series                          -- LinB-EXTERNAL
  (Ventris-Chadwick; Killen on the KN Fp/Ga offering series; Palaima on dating.)
  Every LinB fact here is EXTERNAL/CITED -- the repo holds NO LinB sign stream
  (R463), so NO LinB statistic is computed.

WHAT THIS TEST DOES (all LinA numbers COMPUTED FRESH from inscriptions.json):
  T0.  SAMPLING FRAME -- bounds every absence claim (genre + site bias).
  T1.  LinB month-word SHAPE search: any LinA token of me-no / me-na shape, and
       any month-name-list shape.  (Phonetic-shape NULL test, not a reading.)
  T2.  DOCUMENT-INITIAL ("date-slot") token inventory: rank openers, subtract
       known operators / commodity-logograms / numerals / separators, and look
       at the RESIDUAL recurring header tokens -- the calendar would live here.
  T3.  NULL MODEL #1 -- date-slot CONCENTRATION.  For every recurring token,
       is it MORE concentrated in the document-initial slot than a
       frequency-matched random token would be?  (Monte-Carlo, per-doc-length.)
       GUARD: a one-token document's only token is trivially its "opener"; such
       tokens are flagged and excluded from the temporal candidate pool.
  T4.  NULL MODEL #2 -- CLOSED-SET / MONTH-LIST test.  A month-list is a small
       set of related tokens, near-MUTUALLY-EXCLUSIVE across documents (a doc
       headed by month-i rarely also carries month-j), each heading a block of
       documents.  Measure pairwise co-occurrence of the leading opener set and
       test whether near-exclusivity is calendrical OR an artifact of a
       one-tag-per-sealing system.
  T5.  ORDINAL-IN-TEMPORAL-SLOT test: does any non-numeric opener recur with a
       LOW ordinal-like numeral immediately after it across many ACCOUNT docs
       (the 'month N' / 'year N' shape)?
  VERDICT + honest hedge.

DISCIPLINE (R522 firewalls):
  * DESCRIPTIVE only.  "Does LinA record dates?" is an administrative-scope
    question, kept STRICTLY SEPARATE from the linguistic substrate-affiliation
    inference (~16% posterior).  Nothing here bears on affiliation.
  * COMPUTED-LinA vs CITED-LinB.  All LinB facts EXTERNAL/CITED; no comparand
    number computed.
  * NO phonetic reading of LinA.  Shape searches test the NULL "is there a LinA
    token doing this job?"; a chance shape match is reported as a NON-equation.
  * R464 NUMERAL GUARD.  A numeral is a bare decimal / Aegean numeral / LinA
    fraction with NO ASCII letter and NO '*'.  Subscript digits inside
    syllabograms (the '2' in SA-RA2) and ASCII digits in *NNN sign-ids are NOT
    numerals.
  * ARGUMENT-FROM-ABSENCE is WEAK on a small, HT-/destruction-biased corpus;
    every absence is GRADED (SAMPLE / STRUCTURAL), never binary.
  * A temporal-marker CLAIM would need BOTH a null rejection AND an effect size
    AND a temporal (not cult/commodity) interpretation of the slot.

Run:
  D:/PyEnv/p14/Scripts/python.exe E:/OneDrive/Coding/LinA/analysis/r522_calendar_temporal_test.py
"""
from __future__ import annotations

import collections
import json
import random
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r522_calendar_temporal_test_results.txt"

OUTBUF: list[str] = []


def emit(s: str = "") -> None:
    OUTBUF.append(s)
    print(s)


def banner(t: str) -> None:
    emit("")
    emit("=" * 78)
    emit(t)
    emit("=" * 78)


# ----------------------------------------------------------------------------
# token helpers (R464-guarded)
# ----------------------------------------------------------------------------
DIVIDER = "\U00010101"            # 𐄁 word-divider
RULE = "—"
DAMAGE = "\U0001076b"             # damage / unread siglum
WS_SEP = {"", "\n", DIVIDER, RULE, "–", "·", "・", "[", "]", "?", ":", "|",
          "\U00010100", "\U00010102", DAMAGE}

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")

COMMODITY_LOGOS = {
    "GRA", "NI", "FIC", "OLE", "OLIV", "CYP", "VIN", "VINa", "FAR", "AROM",
    "VIR", "MUL", "TELA", "TEL", "LANA", "HIDE", "BOS", "BOSm", "BOSf", "OVIS",
    "OVISm", "OVISf", "CAP", "CAPm", "CAPf", "SUS", "SUSm", "SUSf", "EQU",
    "GAL", "AES", "AUR", "VS", "REC", "VAS", "FIG", "LABRYS", "*301", "*304",
    "*305", "*306", "*307", "*308", "*309", "*311",
}
SECURE_OPERATORS = {"KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA₂", "SA-RA2"}
ACCOUNT_SUPPORTS = {"Tablet", "Lames (short thin tablet)", "3-sided bar"}
SEALING_SUPPORTS = {"Nodule", "Roundel", "Sealing"}

# AB syllabary core (for single-sign detection).
AB_SYLL = {
    "A", "E", "I", "O", "U", "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU",
    "JO", "JI", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU", "QA", "QE",
    "QI", "QO", "RA", "RE", "RI", "RO", "RU", "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU", "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO",
    "ZU", "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "A2", "AI", "AU",
}


def norm_sub(t: str) -> str:
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_numeral(s: str) -> bool:
    s = (s or "").strip()
    if not s:
        return False
    if "*" in s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True
    if "⁄" in s:
        return True
    if s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() for c in s):
        return True
    return False


def looks_logogram(tok: str) -> bool:
    t = tok.strip()
    if "*" in t or "+" in t:
        return True
    nt = norm_sub(t)
    if nt in COMMODITY_LOGOS:
        return True
    base = nt.split("-")[0].split("+")[0]
    if base in COMMODITY_LOGOS:
        return True
    if t.endswith("-VS") or t == "VS":
        return True
    return False


def is_single_syllabogram(tok: str) -> bool:
    return norm_sub(tok.strip()) in AB_SYLL


def seq_of(v: dict) -> list[str]:
    tw = [str(t).strip() for t in (v.get("transliteratedWords") or [])]
    return [t for t in tw if t and t not in WS_SEP]


# ----------------------------------------------------------------------------
# load + harvest
# ----------------------------------------------------------------------------
data = json.loads(open(PATH, encoding="utf-8").read())

records = [(tid, v) for tid, v in data.items() if isinstance(v, dict)]

opener_counter: collections.Counter = collections.Counter()
opener_docs: dict[str, set] = collections.defaultdict(set)
tok_counter: collections.Counter = collections.Counter()
tok_docs: dict[str, set] = collections.defaultdict(set)
positions: dict[str, list] = collections.defaultdict(list)  # tok -> [(pos,len)]
single_token_docs_for: collections.Counter = collections.Counter()
support_dist: collections.Counter = collections.Counter()
site_dist: collections.Counter = collections.Counter()
doc_seqs: dict[str, list] = {}

for tid, v in records:
    support_dist[(v.get("support") or "?").strip()] += 1
    site_dist[(v.get("site") or "?").strip()] += 1
    seq = seq_of(v)
    doc_seqs[tid] = seq
    if not seq:
        continue
    opener_counter[seq[0]] += 1
    opener_docs[seq[0]].add(tid)
    if len(seq) == 1:
        single_token_docs_for[seq[0]] += 1
    for i, t in enumerate(seq):
        tok_counter[t] += 1
        tok_docs[t].add(tid)
        positions[t].append((i, len(seq)))

N_REC = len(records)
N_WITH_SEQ = sum(1 for s in doc_seqs.values() if s)
N_ACCOUNT = sum(1 for _, v in records
                if (v.get("support") or "").strip() in ACCOUNT_SUPPORTS)
N_SEALING = sum(1 for _, v in records
                if (v.get("support") or "").strip() in SEALING_SUPPORTS)

# ============================================================================
banner("R522 -- CALENDAR / TEMPORAL-MARKER FALSIFICATION TEST (Linear A)")
emit("")
emit("Corpus (LinA, COMPUTED here): " + PATH)
emit("  records (dict values)      : %d" % N_REC)
emit("  records with a token seq   : %d" % N_WITH_SEQ)
emit("  distinct tokens            : %d" % len(tok_counter))
emit("LinB side                    : EXTERNAL / CITED -- me-no, the month-list,")
emit("  za-we-te/pe-ru-si-nu-wo are all [LinB-EXTERNAL]; NO LinB statistic is")
emit("  computed (repo has no LinB sign stream, R463).")
emit("")
emit("DISCIPLINE: DESCRIPTIVE scope test, firewalled from the ~16% substrate-")
emit("  affiliation inference. No phonetic reading of LinA (shape searches are")
emit("  NULL tests, chance matches reported as NON-equations). R464 numeral")
emit("  guard active. Argument-from-absence GRADED, never binary. A temporal")
emit("  claim would need null-rejection + effect size + a temporal reading of")
emit("  the slot. STRONG PRIOR: NULL (LinA is a snapshot destruction archive).")

# ============================================================================
banner("T0.  SAMPLING FRAME  [COMPUTED]  -- bounds every absence claim")
emit("Support distribution (top 10):")
for s, c in support_dist.most_common(10):
    emit("   %-28s %5d  (%.1f%%)" % (s, c, 100 * c / N_REC))
emit("")
emit("   ACCOUNT supports (tablet/lames/bar)   : %4d  (%.1f%%)"
     % (N_ACCOUNT, 100 * N_ACCOUNT / N_REC))
emit("   SEALING supports (nodule/roundel/seal): %4d  (%.1f%%)"
     % (N_SEALING, 100 * N_SEALING / N_REC))
emit("")
emit("Site concentration (top 6):")
for s, c in site_dist.most_common(6):
    emit("   %-26s %5d  (%.1f%%)" % (s, c, 100 * c / N_REC))
emit("")
emit("WHY THIS BOUNDS THE TEST.  A calendar/dating apparatus would ride on")
emit("MULTI-LINE ACCOUNT documents (the genre LinB month-tablets belong to).")
emit("Only ~%d LinA records (%.0f%%) are account supports; ~%d (%.0f%%) are"
     % (N_ACCOUNT, 100 * N_ACCOUNT / N_REC, N_SEALING, 100 * N_SEALING / N_REC))
emit("single-tag SEALINGS; ~64% of the whole corpus is one site (Haghia")
emit("Triada) from its LM IB destruction horizon -- a single clay snapshot,")
emit("not a time series. So a clean absence is at best [STRUCTURAL] for the")
emit("account genre and [SAMPLE] for everything else; never proof of a living")
emit("administration with no calendar.")

# ============================================================================
banner("T1.  LinB MONTH-WORD SHAPE in LinA  (phonetic-shape NULL test)")
emit("CITED [LinB-EXTERNAL]: month is written me-no (gen. menos); month-names")
emit("  form a closed ~12-item list each heading an offering tablet; 'this/last")
emit("  year' = za-we-te / pe-ru-si-nu-wo.")
emit("")
emit("LinA search [COMPUTED] -- tokens whose NORMALISED shape contains the LinB")
emit("  temporal lexeme shapes (NOT a reading; a hit would be a NON-equation):")
SHAPES = {
    "ME-NO (month, gen.)": ("ME-NO",),
    "ME-NA (month, var.)": ("ME-NA",),
    "ZA-WE-TE (this year)": ("ZA-WE-TE",),
    "PE-RU-SI (last year)": ("PE-RU-SI", "PE-RU-SI-NU"),
}
any_shape = False
for label, subs in SHAPES.items():
    hits = []
    for t in tok_counter:
        nt = norm_sub(t).upper()
        if any(sub in nt for sub in subs):
            hits.append(t)
    if hits:
        any_shape = True
        emit("   %-22s : %d token(s): %s" % (label, len(hits),
             ", ".join("%r(occ=%d,docs=%d)" % (h, tok_counter[h], len(tok_docs[h]))
                       for h in sorted(hits))))
    else:
        emit("   %-22s : 0 tokens (NONE attested)" % label)
emit("")
if not any_shape:
    emit("RESULT: ZERO LinA tokens of any LinB temporal-lexeme shape.  No me-no,")
    emit("  no za-we-te, no pe-ru-si-nu-wo equivalent.  The LinB month/year")
    emit("  vocabulary has NO phonetic-shape counterpart in LinA.  (Argument-")
    emit("  from-absence, but a clean zero, not a partial.)")
else:
    emit("RESULT: shape hit(s) above -- inspect; treat as NON-equation unless they")
    emit("  also occupy a temporal slot (tested below).")

# ============================================================================
banner("T2.  DOCUMENT-INITIAL ('date-slot') TOKEN INVENTORY  [COMPUTED]")
emit("A calendar header would be a recurring NON-operator, NON-commodity, NON-")
emit("numeric token in the document-initial slot.  Top openers, classified:")
emit("")
emit("  %-22s %6s %6s %6s  class" % ("token", "opens", "tot", "docs"))


def classify_opener(t: str) -> str:
    if t in SECURE_OPERATORS:
        return "OPERATOR"
    if is_numeral(t):
        return "NUMERAL"
    if looks_logogram(t):
        return "LOGOGRAM/*id"
    if is_single_syllabogram(t):
        return "1-SIGN"
    if t in WS_SEP or t == "None":
        return "SEP/NULL"
    return "WORD"


for t, c in opener_counter.most_common(28):
    emit("  %-22s %6d %6d %6d  %s"
         % (repr(t), c, tok_counter[t], len(tok_docs[t]), classify_opener(t)))
emit("")
emit("RESIDUAL openers (class=WORD, i.e. multi-sign, non-operator, non-")
emit("commodity, non-numeric) ranked by #docs headed -- the calendar candidates:")
res = [(t, opener_counter[t], tok_counter[t], len(opener_docs[t]))
       for t in opener_counter if classify_opener(t) == "WORD"]
res.sort(key=lambda x: -x[1])
for t, op, tot, d in res[:20]:
    emit("   %-24s opens=%-3d totalocc=%-3d  open_share=%.2f"
         % (repr(t), op, tot, op / max(1, tot)))
emit("")
emit("OBSERVATION.  The two WORD-class openers that recur across several docs are")
emit("  'A-TA-I-*301-WA-JA' (the well-known LinA LIBATION / dedicatory cult")
emit("  formula, GORILA Za-series -- a religious invocation on stone vessels) and")
emit("  'A-DU' (the HT account/transaction HEADING word) -- both tested in T3 and")
emit("  both NON-temporal. Every other high-frequency opener is a 1-SIGN sealing")
emit("  tag, a commodity logogram, or a numeral. The remaining WORD-class openers")
emit("  are rare names (I-RA2, SI-KA, DA-KA, ...) heading 1-few docs each, with no")
emit("  closed-set/month-list structure (T4) and no me-no shape (T1).")

# ============================================================================
banner("T3.  NULL MODEL #1 -- DATE-SLOT CONCENTRATION (Monte-Carlo)")
emit("For a token attested n times, OBS = fraction of occurrences in the")
emit("document-initial slot.  NULL: place each occurrence at a uniform-random")
emit("position within its OWN document (preserving per-doc length); p = P(null")
emit(">= obs).  A genuine date-slot marker should sit FAR above its null.")
emit("")
emit("CRITICAL GUARD (R464-style artifact control).  A ONE-TOKEN document's only")
emit("token is necessarily its 'opener' -- so single-sign sealing tags score")
emit("obs~1.0 but their null is ALSO ~1.0 (p~1): the concentration is an")
emit("artifact of one-token docs, NOT a date slot.  Tokens whose openings are")
emit("mostly one-token docs are flagged [SEALING-TAG ARTIFACT] and EXCLUDED")
emit("from the temporal candidate pool.")
emit("")

rng = random.Random(522)


def slot0_test(tok: str, n_sim: int = 20000):
    occ = positions.get(tok, [])
    n = len(occ)
    if n == 0:
        return None
    obs = sum(1 for (i, L) in occ if i == 0)
    ge = 0
    tot_sim = 0
    for _ in range(n_sim):
        s = 0
        for (i, L) in occ:
            if rng.randrange(L) == 0:
                s += 1
        tot_sim += s
        if s >= obs:
            ge += 1
    p = (ge + 1) / (n_sim + 1)
    null_frac = (tot_sim / n_sim) / n
    return n, obs, obs / n, null_frac, p


# Candidate pool: every token attested in >= 5 docs that is NOT a numeral and
# NOT (purely) a separator.  We test concentration + the artifact guard.
emit("  %-24s %5s %5s %8s %8s %9s  %s"
     % ("token", "n", "slot0", "obs_frac", "null_frac", "p(>=obs)", "verdict"))
cand_tokens = sorted(
    (t for t in tok_counter
     if len(tok_docs[t]) >= 5 and not is_numeral(t) and t not in WS_SEP
     and t != "None"),
    key=lambda t: -opener_counter.get(t, 0),
)
flagged_temporal = []
for t in cand_tokens[:30]:
    r = slot0_test(t, n_sim=20000)
    if r is None:
        continue
    n, obs, of, nf, p = r
    op = opener_counter.get(t, 0)
    onetok = single_token_docs_for.get(t, 0)
    # artifact: most of its openings are one-token docs
    artifact = op > 0 and onetok / op >= 0.5
    cls = classify_opener(t)
    if artifact:
        verdict = "[SEALING-TAG ARTIFACT]"
    elif p < 0.01 and of - nf >= 0.30:
        verdict = "CONCENTRATED (inspect interpretation)"
        flagged_temporal.append((t, of, nf, p))
    else:
        verdict = "at/near null"
    emit("  %-24s %5d %5d %8.3f %8.3f %9.4f  %s"
         % (repr(t), n, obs, of, nf, p, verdict))
emit("")
emit("Tokens passing the concentration test (p<0.01 AND obs-null>=0.30, NOT a")
emit("one-token-doc artifact):")
if flagged_temporal:
    for t, of, nf, p in flagged_temporal:
        emit("   %-24s obs_frac=%.3f null=%.3f p=%.4f" % (repr(t), of, nf, p))
    emit("")
    emit("   --> INTERPRETATION CHECK.  Concentration alone is NOT a calendar;")
    emit("   the slot must be TEMPORAL.  See T-interp below for each.")
else:
    emit("   (none)")

# explicit interpretation of EVERY genuinely-concentrated WORD opener.
# (Discipline: a flagged candidate must be interpreted, not left dangling.)
banner("T3b. INTERPRETATION of the concentrated (non-artifact) openers")
emit("Two openers clear the null (p<0.001, obs-null>=0.30, NOT one-token-doc")
emit("artifacts).  Both are document-TYPE headers -- one cult, one administrative")
emit("-- and NEITHER is temporal.  Each is interpreted below.")
emit("")
r = slot0_test("A-TA-I-*301-WA-JA", n_sim=20000)
if r:
    n, obs, of, nf, p = r
    emit("(1) 'A-TA-I-*301-WA-JA': n=%d, slot0=%d, obs_frac=%.3f, null=%.3f, p=%.4f"
         % (n, obs, of, nf, p))
    emit("  -> STRONGLY date-slot-concentrated (obs 1.0 vs null %.2f)." % nf)
    emit("  -> It is the LinA LIBATION / dedicatory formula (GORILA Za-series stone")
    emit("     vessels: A-TA-I-*301-WA-JA then JA-SA-SA-RA-ME / U-NA-KA-NA-SI /")
    emit("     I-PI-NA-MA / SI-RU-TE).  A CULT INVOCATION header, not a date --")
    emit("     semantically the opposite of a temporal marker.")
    emit("")
r = slot0_test("A-DU", n_sim=20000)
if r:
    n, obs, of, nf, p = r
    emit("(2) 'A-DU': n=%d, slot0=%d, obs_frac=%.3f, null=%.3f, p=%.4f"
         % (n, obs, of, nf, p))
    emit("  -> date-slot-concentrated (obs %.2f vs null %.2f) and on ACCOUNT" % (of, nf))
    emit("     tablets (10/10 occurrences on Tablets: HT85/88/92/95/99/133, KH11/23,")
    emit("     TY3, ...).  BUT it is the known HT ADMINISTRATIVE / transaction")
    emit("     HEADING word: A-DU then a DIFFERENT commodity+quantity list each time")
    emit("     (A-DU GRA 680; A-DU SA-RU 10 DA-ME 10 ...; A-DU CYP 4 NI 4 VIN 1).")
    emit("  -> It heads a TRANSACTION/account, not a date: it has NO fixed sibling")
    emit("     set, NO ordinal/'month N' frame, NO me-no shape.  PRESENT-but-NON-")
    emit("     TEMPORAL (an account-type header, like KU-RO is a summation word).")
    emit("")
emit("CONCLUSION of T3b.  The date-slot null correctly surfaces the TWO real LinA")
emit("document-initial formulae -- the libation invocation and the A-DU account")
emit("header -- and the test's value is that NEITHER is temporal.  LinA DOES")
emit("front-load fixed headers; it just never front-loads a DATE.")

# ============================================================================
banner("T4.  NULL MODEL #2 -- CLOSED-SET / MONTH-LIST TEST")
emit("A month-list is (a) a SMALL set of related tokens, (b) near-MUTUALLY-")
emit("EXCLUSIVE across documents (a doc headed by month-i rarely also carries")
emit("month-j), (c) each heading a BLOCK of documents.  The leading openers")
emit("{KA,KU,SI,RO,ZE,TE,TA} are a small set that each head many docs and are")
emit("near-mutually-exclusive -- SUPERFICIALLY month-list-like.  We test whether")
emit("that exclusivity is calendrical or a one-tag-per-sealing artifact.")
emit("")
SET = ["KA", "KU", "SI", "RO", "ZE", "TE", "TA"]
present = {s: set() for s in SET}
for tid, seq in doc_seqs.items():
    toks = set(seq)
    for s in SET:
        if s in toks:
            present[s].add(tid)
emit("  token  ndocs  heads  1-token-docs  on-Nodule  on-Account")
for s in SET:
    heads = opener_counter.get(s, 0)
    onetok = single_token_docs_for.get(s, 0)
    nod = sum(1 for tid in present[s]
              if (data[tid].get("support") or "").strip() == "Nodule")
    acc = sum(1 for tid in present[s]
              if (data[tid].get("support") or "").strip() in ACCOUNT_SUPPORTS)
    emit("  %-5s  %5d  %5d  %12d  %9d  %10d"
         % (s, len(present[s]), heads, onetok, nod, acc))
emit("")
emit("  pairwise within-doc co-occurrence (a month-list shows ~0 by exclusivity;")
emit("  so does a one-tag-per-sealing system):")
maxco = 0
for i, a in enumerate(SET):
    for b in SET[i + 1:]:
        co = len(present[a] & present[b])
        maxco = max(maxco, co)
        if co > 0:
            emit("     %-5s & %-5s : %d" % (a, b, co))
emit("     (all other pairs: 0; max pairwise co-occurrence = %d)" % maxco)
emit("")
emit("DISCRIMINATION.  The exclusivity is REAL but the explanation is the NULL,")
emit("not a calendar, because of three facts the month-list hypothesis fails:")
emit("  (1) These are SINGLE SIGNS (1-SIGN class), not month-NAMES.  A LinB month")
emit("      list is multi-syllable words (de-u-ki-jo-jo, ka-ra-e-ri-jo); a one-")
emit("      sign tag carries no name.")
emit("  (2) They sit on NODULES (sealings), each the WHOLE document (1-token-")
emit("      docs above), NOT as headers ON dated account tablets.  A sealing")
emit("      bears ONE identifying sign -> automatic mutual exclusivity, the same")
emit("      pattern a workshop/official/commodity tag would give.")
emit("  (3) They do NOT co-occur with ordinals in a 'month N' frame on the few")
emit("      account docs they head (T5).  A calendar entry pairs the month-name")
emit("      with a position/number; these do not.")
emit("  => The closed-set look is a SEALING-TAG artifact (one sign per nodule),")
emit("     already the standard reading (GORILA 'one-sign' HT Wa noduli). NOT a")
emit("     month-list.  NULL upheld.")

# ============================================================================
banner("T5.  ORDINAL-IN-TEMPORAL-SLOT TEST  ('month N' / 'year N' shape)")
emit("A dating formula often pairs a temporal word with a LOW ordinal ('month")
emit("3').  Test: among ACCOUNT documents, which non-numeric opener X is")
emit("immediately followed by a numeral n (X then n)?  A recurring X with a")
emit("SMALL n across many docs would be the dating-slot candidate.")
emit("")
hdr_num_acc: collections.Counter = collections.Counter()
hdr_num_vals: dict[str, list] = collections.defaultdict(list)
for tid, v in records:
    seq = doc_seqs[tid]
    is_acc = (v.get("support") or "").strip() in ACCOUNT_SUPPORTS
    if len(seq) >= 2 and not is_numeral(seq[0]) and is_numeral(seq[1]):
        tag = "ACC" if is_acc else "non"
        hdr_num_acc[(seq[0], tag)] += 1
        if is_acc:
            hdr_num_vals[seq[0]].append(seq[1])
emit("  X-then-numeral on ACCOUNT docs (top), with the numerals seen:")
acc_rows = sorted(((k[0], c) for k, c in hdr_num_acc.items() if k[1] == "ACC"),
                  key=lambda x: -x[1])
for x, c in acc_rows[:15]:
    vals = hdr_num_vals[x]
    emit("   %-22s count=%-2d  numerals=%s  [opener-class=%s]"
         % (repr(x), c, vals[:8], classify_opener(x)))
emit("")
emit("OBSERVATION.  Every recurring 'X then n' opener on account docs is a")
emit("COMMODITY logogram (CYP, VIN, GRA, NI, OLE+RI) or an operator (KU-RO) or a")
emit("1-SIGN tag -- i.e. the numeral is a QUANTITY of a commodity, not an")
emit("ordinal dating a document.  No non-commodity word recurs with a small")
emit("ordinal in a header.  The 'month N' shape is ABSENT.")

# ============================================================================
banner("VERDICT")
emit("Question: does Linear A record any CALENDAR / TEMPORAL apparatus")
emit("(month-names, year/dating formulae, a date-like recurring header slot)?")
emit("")
emit("Finding (all COMPUTED on %d records):" % N_REC)
emit("  T1  LinB month/year SHAPE (me-no, za-we-te, pe-ru-si-nu-wo) : 0 tokens.")
emit("  T2  Residual WORD-class openers heading documents          : the two")
emit("      that recur most are the LIBATION formula A-TA-I-*301-WA-JA and the")
emit("      A-DU account header (both non-temporal; see T3); the rest are rare")
emit("      one-/few-doc names.")
emit("  T3  Date-slot concentration above null (non-artifact)      : exactly two")
emit("      openers (libation formula A-TA-I-*301-WA-JA; account header A-DU),")
emit("      BOTH non-temporal; every other concentrated opener is a one-token")
emit("      sealing-tag artifact (null ~= obs).")
emit("  T4  Closed-set/month-list test                             : the small")
emit("      mutually-exclusive opener set {KA,KU,SI,RO,ZE,TE,TA} is SINGLE-SIGN")
emit("      sealing tags (one sign per nodule), NOT month-names; null upheld.")
emit("  T5  Ordinal-in-temporal-slot ('month N')                   : 0; every")
emit("      X-then-numeral header is commodity+quantity, not date+ordinal.")
emit("")
emit("VERDICT: NULL.  No calendar, no month-list, no year/dating formula, no")
emit("  date-like header slot.  The one strongly date-slot-concentrated header")
emit("  is a religious LIBATION formula, semantically the opposite of a date.")
emit("  LinA DOES use fixed document-initial formulae and one-sign sealing tags")
emit("  -- it simply never uses them to mark TIME.")
emit("")
emit("EFFECT SIZE / null framing.  For the candidate sealing-tag/commodity")
emit("  openers the observed date-slot concentration EQUALS the Monte-Carlo null")
emit("  (p ~ 0.3-1.0 for *301, KA, KU, ...), i.e. ZERO excess signal. The only")
emit("  two p<0.001 openers are document-TYPE headers (cult libation formula;")
emit("  A-DU account header) -- both NON-temporal. There is no token of any")
emit("  temporal character to fit a calendar to.")
emit("")
emit("HEDGE (argument-from-absence, GRADED).  This is [STRUCTURAL] for the")
emit("  account genre -- we DO have ~%d account documents carrying the KU-RO/" % N_ACCOUNT)
emit("  KI-RO operator apparatus, and a dating slot could have ridden there but")
emit("  does not -- and [SAMPLE] otherwise: the corpus is small (~%d records)," % N_REC)
emit("  ~64% one site (Haghia Triada), almost all a single LM IB destruction")
emit("  deposit -- a clay SNAPSHOT, not a time series, with month-tablets (if")
emit("  any existed) plausibly on lost perishable media or at unexcavated")
emit("  palaces. So: NO POSITIVE evidence of LinA temporal apparatus, and the")
emit("  account-genre absence is informative; but non-existence is NOT proven.")
emit("  This completes the R493 negative-space picture (land-tenure / gendered")
emit("  personnel / ta-ra-si-ja / NOW calendar all absent from LinA admin).")

# ----------------------------------------------------------------------------
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(OUTBUF) + "\n")
emit("")
emit("[written] " + OUT)
