"""R480 -- THE LINEAR A TEXTILE / CLOTH (TELA / *164) SUBSYSTEM.
===============================================================================

QUESTION
--------
The commodity-subsystem series has consolidated grain GRA (R445), oil OLE/OLIV
(R448) and the CYP/aromatic specialty register (R457, with Khania flagged as an
aromatic / luxury / TEXTILE hub).  R470's commodity-basket network found TEXTILE
(TELA/cloth) too SPARSE to cluster (TELA on just 2 tablets).  R480 is the
dedicated individual-commodity pass on TEXTILES: does a textile subsystem emerge,
or is it a disciplined NULL?

WHAT COUNTS AS "TEXTILE" HERE (learned from _probe_r480_textile*.py on raw data)
-------------------------------------------------------------------------------
The GORILA cloth/textile apparatus splits into FOUR encodings in this corpus:

  (A) TELA -- the GORILA cloth IDEOGRAM proper (the loom/cloth picture).  In this
      corpus it occurs on a SINGLE tablet (HT38, Haghia Triada) as two ligatured
      forms: TELA+KU (qty 2) and TELA+*312 (qty 1).  bareN = 0.  That is the
      ENTIRE attestation of the textile ideogram.  [Confirms R465 ligN(TELA)=2.]

  (B) *164 -- a star-sign the database tentatively glosses "textile?" and that
      R378 reported as a Khania-enriched signature.  In this corpus *164 occurs
      15x.  THIRTEEN are BARE single-sign KHANIA ROUNDELS (KHWc20xx/21xx: the
      glyph U+10650 alone, NO numeral); the other two are SYLLABIC uses of the
      sign inside words: RA-*164-TI (HT19 tablet) and *164-RI-DA (Thera loom
      weight).  So *164 is a SIGN with a logographic (roundel-commodity) use AND
      a phonographic (in-word) use -- a homophony split (cf. R439 *301).

  (C) MA-RU -- the LinB wool word ma-ru = wool, here as the syllabic lexemes
      MA-RU, MA-RU-ME (x3 on HT24a), KI-MA-RU, MA-RU-A, TI-MA-RU-WI-TE.  These
      are WORDS (wool/textile-related vocabulary), NOT the TELA ideogram; they
      are reported as the LEXICAL textile layer, kept separate from the ideogram.

  (D) No LANA, no *54, no *158/*160/*166 cloth ideograms exist in the corpus
      (verified: the only cloth-range star signs present are *82,*86,*118,*131,
      *164, and none but *164 has a textile reading).

METHOD
------
1. CENSUS each layer (A/B/C) with exact token forms, attestations, supports,
   sites, glyph codepoints.  DOCUMENT the encoding.
2. SCALE: textile entries / quantities vs grain, oil, aromatic (re-using the
   same numeral-run loader) -- to place the textile "subsystem" on the scale.
3. CLOTH TYPES: does TELA take sub-type adjuncts (cloth grades/kinds) like
   CYP+D/E (R457) and the R465 ligature grammar?  Re-VERIFY against R465's
   actual TELA finding (ligN=2) rather than inherit a claim.
4. THE KHANIA TEXTILE-HUB CLAIM (R378/R457): test *164's Khania concentration
   against a PROPER BASELINE -- Khania owns ~70% of all roundels in the corpus,
   so "*164 is on Khania roundels" must be weighed against Khania's roundel
   dominance, not against uniform document frequency.
5. FUNCTION: production / tribute / luxury?  Co-occurrence with PNs, commodities,
   totals (the wool record HT24a; the lone TELA tablet HT38).

EPISTEMIC DISCIPLINE (post-audit)
---------------------------------
Textiles are EXPECTED sparse; N is stated up front and hedged HARD.  ROBUST
DESCRIPTIVE layer only -- NO phonetic claim (the *164 sound-value is off-limits;
ma-ru's wool reading is a LinB carry-over flagged as such).  The "Khania textile
hub" reading gets a baseline and is reported as the WEAK, roundel-confounded
claim it is.  Artefact guards: *164 the SIGN vs *164 the *NNN-id numeral are NOT
conflated (the R464 pitfall); subscripts normalised before isdigit-style tests;
single-sign roundels are recognised as carrying NO numeral by design.

Stdlib only.  Python 3.14.  No PYTHONIOENCODING.  Descriptive; no phonetic claim.
Do NOT commit (user commits centrally).
"""
from __future__ import annotations

import collections
import io
import json
import math
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# =====================================================================
# PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r480_textile_subsystem_results.txt"

# =====================================================================
# TOKEN HELPERS  (R445 / R457 / R465 / R470 conventions, unified)
# =====================================================================
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
DAMAGE = "\U0001076b"
WORD_DIV = {"\U00010101", "\U00010100", "\U00010102"}
SEP = {"", "\n", "—", "–", "𐄁", "·", "・", "[", "]", "?", " ", "≈"} | WORD_DIV
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
LATIN = re.compile(r"[A-Za-z]")

# Fraction token -> value (R397/R422/R445/R448/R457 union).
FRAC = {
    "¹⁄₂": 0.5, "¹⁄₃": 1.0 / 3, "¹⁄₄": 0.25, "¹⁄₅": 0.2, "¹⁄₆": 1.0 / 6,
    "¹⁄₇": 1.0 / 7, "¹⁄₈": 0.125, "¹⁄₁₆": 1.0 / 16,
    "²⁄₃": 2.0 / 3, "²⁄₅": 0.4, "³⁄₄": 0.75, "³⁄₈": 0.375, "³⁄₅": 0.6,
    "⁴⁄₅": 0.8, "⁵⁄₈": 0.625,
    "≈ ¹⁄₄": 0.25, "≈ ¹⁄₆": 1.0 / 6, "≈ ¹⁄₃": 1.0 / 3, "≈ ¹⁄₂": 0.5,
}

SITE_SHORT = {
    "Haghia Triada": "HT", "Khania": "KH", "Phaistos": "PH", "Knossos": "KN",
    "Zakros": "ZA", "Palaikastro": "PK", "Malia": "MA", "Thera": "TH",
    "Iouktas": "IO", "Arkhalkhori": "ARKH", "Petras": "PE", "Syme": "SY",
    "Kea": "KEA", "Tylissos": "TY", "Gournia": "GO", "Miletos": "MI",
    "Pyrgos": "PY", "Crete": "CR", "Psykhro": "PS", "Milos": "ML",
    "Mokhilos": "MK",
}


def norm_sub(t: str) -> str:
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_int_token(s: str) -> bool:
    return bool(NUM_RE.match(s.strip())) if isinstance(s, str) else False


def frac_value(s: str):
    return FRAC.get(s.strip()) if isinstance(s, str) else None


def is_numeral(s: str) -> bool:
    """Entirely numeric/fractional token.  A subscripted syllabogram (PA3) is NOT
    a numeral (it carries a Latin letter); U+1076B (damage) is NOT a numeral;
    a '*NNN' star-sign id is NOT a numeral (it carries '*' and a letter-free but
    star-prefixed form -- guarded by the LATIN/'*' checks).  [R464 guard.]"""
    s = (s or "").strip()
    if not s or s in SEP:
        return False
    if LATIN.search(s):
        return False
    if "*" in s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if "⁄" in s or any(c in FRAC_CHARS for c in s):
        return True
    return False


def is_fraction(s: str) -> bool:
    s = (s or "").strip()
    if not is_numeral(s):
        return False
    if NUM_RE.match(s):
        return False
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return False
    return True


def site_of(rec) -> str:
    s = (rec.get("site") or "").strip()
    return SITE_SHORT.get(s, s[:6] if s else "(none)")


def support_of(rec) -> str:
    return (rec.get("support") or "?").strip()


def clean_seq(rec):
    """Content tokens (drop dividers, newlines, damage)."""
    out = []
    for t in (rec.get("transliteratedWords") or []):
        if not isinstance(t, str):
            continue
        s = t.strip()
        if s in SEP or s == "\n" or DAMAGE in s:
            continue
        out.append(s)
    return out


def read_numeral_run(tokens, start):
    """From index `start`, read a numeral run; return (value, raw_list, exact)."""
    value = 0.0
    has = False
    raw = []
    exact = True
    i = start
    n = len(tokens)
    while i < n:  # skip leading dividers
        t = tokens[i].strip() if isinstance(tokens[i], str) else ""
        if t in WORD_DIV or t == "":
            i += 1
            continue
        break
    while i < n:
        t = tokens[i].strip() if isinstance(tokens[i], str) else ""
        if t in WORD_DIV or t == "":
            i += 1
            continue
        if t == "\n" or DAMAGE in t:
            break
        if is_int_token(t):
            value += int(t); has = True; raw.append(t); i += 1; continue
        fv = frac_value(t)
        if fv is not None:
            value += fv; has = True; raw.append(t)
            if t.startswith("≈"):
                exact = False
            i += 1
            continue
        # a bare fraction not in FRAC table but numeric-looking
        if is_fraction(t):
            has = True; raw.append(t); exact = False; i += 1; continue
        break
    return (value if has else None, raw, exact)


def has_fraction_after(tokens, start):
    _, raw, _ = read_numeral_run(tokens, start)
    return any((frac_value(r) is not None) or is_fraction(r) for r in raw)


def binom_two_sided(k: int, n: int) -> float:
    if n == 0:
        return 1.0
    kk = max(k, n - k)
    tail = sum(math.comb(n, i) * (0.5 ** n) for i in range(kk, n + 1))
    return min(1.0, 2.0 * tail)


def hyper_sf(k, K, n, N):
    """P(X >= k) for Hypergeometric(N, K, n) -- enrichment tail (inclusive)."""
    if N <= 0 or K <= 0 or n <= 0:
        return 1.0
    lo = max(0, n - (N - K))
    hi = min(K, n)
    if k <= lo:
        return 1.0
    denom = math.comb(N, n)
    s = 0
    for x in range(max(k, lo), hi + 1):
        s += math.comb(K, x) * math.comb(N - K, n - x)
    return s / denom


# =====================================================================
# TEXTILE-LAYER PREDICATES
# =====================================================================
def is_tela_ideogram_token(tok: str) -> bool:
    """The GORILA cloth IDEOGRAM TELA, bare or ligatured (TELA / TELA+KU /
    TELA+*312 / LANA).  Excludes the *164 sign and the MA-RU lexemes."""
    n = norm_sub(tok)
    # match TELA as a whole hyphen/plus token-head, or LANA / TEL(A)
    for chunk in n.split("-"):
        head = chunk.split("+")[0]
        if head in ("TELA", "TEL", "LANA"):
            return True
    return False


def tela_adjuncts(tok: str):
    """Adjunct letters/signs on a TELA ideogram token (TELA+KU -> ['KU'])."""
    n = norm_sub(tok)
    adjs = []
    for chunk in n.split("-"):
        parts = chunk.split("+")
        if parts[0] in ("TELA", "TEL", "LANA"):
            adjs.extend(p for p in parts[1:] if p)
    return adjs if adjs else ["(bare)"]


STAR164_BARE_RE = re.compile(r"^\*164$")


def is_star164_logogram(tok: str) -> bool:
    """The *164 sign used LOGOGRAPHICALLY: the whole token is '*164' (a roundel/
    ledger commodity slot).  NOT the in-word syllabic use (RA-*164-TI)."""
    return bool(STAR164_BARE_RE.match(norm_sub(tok).strip()))


def is_star164_syllabic(tok: str) -> bool:
    """*164 embedded inside a hyphen WORD (RA-*164-TI, *164-RI-DA) -- the sign
    used phonographically, not as a commodity logogram."""
    n = norm_sub(tok).strip()
    if is_star164_logogram(n):
        return False
    return "*164" in n


MARU_RE = re.compile(r"(^|[-+])MA-RU([-+]|$)")


def is_maru_lexeme(tok: str) -> bool:
    """The LinB wool word ma-ru as a syllabic lexeme: MA-RU, MA-RU-ME, KI-MA-RU,
    MA-RU-A, TI-MA-RU-WI-TE.  (LinB carry-over gloss = wool; flagged TIER-3.)"""
    n = norm_sub(tok).strip().upper()
    return bool(MARU_RE.search(n))


# =====================================================================
# LOAD
# =====================================================================
data = json.loads(DATA.read_text(encoding="utf-8"))
N_TOTAL = sum(1 for r in data.values() if isinstance(r, dict))

# Corpus-wide denominators for baselines.
site_doc = collections.Counter()
support_doc = collections.Counter()
site_support = collections.defaultdict(collections.Counter)
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    site_doc[site_of(rec)] += 1
    support_doc[support_of(rec)] += 1
    site_support[support_of(rec)][site_of(rec)] += 1
N_ROUNDEL = support_doc.get("Roundel", 0)


# =====================================================================
# 1. CENSUS THE THREE TEXTILE LAYERS
# =====================================================================
# (A) TELA ideogram
tela_forms = collections.Counter()
tela_records = []        # (tid, site, support, token, qty, frac)
tela_adj_ct = collections.Counter()
tela_tablets = set()

# (B) *164 logographic + syllabic
s164_log_records = []    # (tid, site, support, qty, frac)
s164_syl_forms = collections.Counter()
s164_syl_records = []    # (tid, site, support, token)
s164_log_sites = collections.Counter()
s164_log_supports = collections.Counter()
s164_log_tablets = set()

# (C) MA-RU lexemes
maru_forms = collections.Counter()
maru_records = []        # (tid, site, support, token, qty)
maru_tablets = set()

for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    site = site_of(rec)
    sup = support_of(rec)
    tw = [str(x) for x in (rec.get("transliteratedWords") or [])]
    for i, tok in enumerate(tw):
        s = tok.strip()
        if not s or s in SEP:
            continue
        # (A) TELA ideogram
        if is_tela_ideogram_token(s):
            tela_forms[s] += 1
            tela_tablets.add(tid)
            qty, raw, exact = read_numeral_run(tw, i + 1)
            fr = has_fraction_after(tw, i + 1)
            tela_records.append(dict(tid=tid, site=site, sup=sup, tok=s,
                                     qty=qty, frac=fr))
            for a in tela_adjuncts(s):
                tela_adj_ct[a] += 1
        # (B) *164
        if is_star164_logogram(s):
            qty, raw, exact = read_numeral_run(tw, i + 1)
            fr = has_fraction_after(tw, i + 1)
            s164_log_records.append(dict(tid=tid, site=site, sup=sup,
                                         qty=qty, frac=fr))
            s164_log_sites[site] += 1
            s164_log_supports[sup] += 1
            s164_log_tablets.add(tid)
        elif is_star164_syllabic(s):
            s164_syl_forms[s] += 1
            s164_syl_records.append(dict(tid=tid, site=site, sup=sup, tok=s))
        # (C) MA-RU lexemes
        if is_maru_lexeme(s):
            maru_forms[s] += 1
            maru_tablets.add(tid)
            qty, raw, exact = read_numeral_run(tw, i + 1)
            maru_records.append(dict(tid=tid, site=site, sup=sup, tok=s, qty=qty))


# =====================================================================
# 2. SCALE COMPARISON  (textile vs grain / oil / aromatic, same loader)
# =====================================================================
def commodity_total(pred):
    total = 0.0
    n = 0
    tablets = set()
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        tw = [str(x) for x in (rec.get("transliteratedWords") or [])]
        for j, t in enumerate(tw):
            if pred(t.strip()):
                q, raw, ex = read_numeral_run(tw, j + 1)
                if q is not None:
                    total += q; n += 1; tablets.add(tid)
    return total, n, len(tablets)


gra_total, gra_n, gra_tab = commodity_total(
    lambda s: norm_sub(s).split("+")[0].split("-")[0] == "GRA")
ole_total, ole_n, ole_tab = commodity_total(
    lambda s: "OLE" in norm_sub(s) and "OLIV" not in norm_sub(s))
cyp_total, cyp_n, cyp_tab = commodity_total(lambda s: "CYP" in norm_sub(s))

# Textile "recorded units": TELA ideogram numerals + MA-RU lexeme numerals.
# *164 roundels carry NO numeral, so contribute 0 recorded units (by design).
tela_units = sum(e["qty"] for e in tela_records if e["qty"] is not None)
tela_unit_n = sum(1 for e in tela_records if e["qty"] is not None)
maru_units = sum(e["qty"] for e in maru_records if e["qty"] is not None)
maru_unit_n = sum(1 for e in maru_records if e["qty"] is not None)


# =====================================================================
# 3. KHANIA TEXTILE-HUB BASELINE  (proper denominator)
# =====================================================================
# *164 logographic occurrences are 13/13 Khania roundels.  Test against TWO
# baselines:
#   (i) vs UNIFORM document share  (the naive R378-style test): expected
#       *164-docs at KH = n164 * (KH docs / N).
#   (ii) vs ROUNDEL share  (the HONEST test): *164 is a roundel phenomenon, and
#       Khania owns the roundel corpus -- expected *164-roundels at KH =
#       n164_roundel * (KH roundels / all roundels).  This is the baseline that
#       actually controls for "Khania is the roundel site".
n164_log = len(s164_log_records)
kh164 = s164_log_sites.get("KH", 0)
kh_docs = site_doc.get("KH", 0)
kh_roundels = site_support["Roundel"].get("KH", 0)
exp_kh164_uniform = n164_log * kh_docs / N_TOTAL if N_TOTAL else 0.0
# of the n164 logographic, how many are on roundels?
n164_roundel = s164_log_supports.get("Roundel", 0)
exp_kh164_roundel = (n164_roundel * kh_roundels / N_ROUNDEL) if N_ROUNDEL else 0.0
# enrichment p under the roundel baseline (hypergeometric: of N_ROUNDEL roundels,
# kh_roundels are KH; draw n164_roundel *164-roundels; observe kh164 at KH).
p164_roundel = hyper_sf(kh164, kh_roundels, n164_roundel, N_ROUNDEL) \
    if n164_roundel else 1.0
p164_uniform = hyper_sf(kh164, kh_docs, n164_log, N_TOTAL) if n164_log else 1.0


# =====================================================================
# 4. FUNCTION  (co-occurrence on the few textile-bearing documents)
# =====================================================================
# The lone TELA tablet (HT38) and the wool tablets -- what else is on them?
def doc_context(tid):
    rec = data.get(tid)
    if not isinstance(rec, dict):
        return []
    return clean_seq(rec)


tela_doc_ctx = {e["tid"]: doc_context(e["tid"]) for e in tela_records}
maru_doc_ctx = {}
for e in maru_records:
    maru_doc_ctx.setdefault(e["tid"], doc_context(e["tid"]))


# =====================================================================
# REPORT
# =====================================================================
buf = io.StringIO()
def w(s=""):
    buf.write(s + "\n")


def fmt_qty(q):
    if q is None:
        return "--"
    if abs(q - round(q)) < 1e-9:
        return f"{int(round(q)):,}"
    return f"{q:,.2f}"


BAR = "=" * 78
SUB = "-" * 78

w(BAR)
w("R480 -- THE LINEAR A TEXTILE / CLOTH (TELA / *164) SUBSYSTEM")
w(BAR)
w()
w(f"Corpus: {DATA}")
w(f"Records: {N_TOTAL} dict-records.  Roundels in corpus: {N_ROUNDEL}.")
w()
w("Dedicated individual-commodity pass on TEXTILES, after grain (R445), oil")
w("(R448) and the CYP/aromatic register (R457).  R470's basket network found")
w("TEXTILE too SPARSE to cluster (TELA on 2 tablets).  R480 asks whether a")
w("textile subsystem emerges or it is a disciplined NULL.")
w()
w("*** HEADLINE / N UP FRONT (hedge hard): the textile IDEOGRAM is essentially")
w(f"    ABSENT.  TELA proper occurs on {len(tela_tablets)} tablet "
  f"({sum(tela_forms.values())} tokens).  The")
w(f"    candidate cloth sign *164 occurs {n164_log + len(s164_syl_records)}x, "
  f"of which {n164_log} are bare")
w("    single-sign KHANIA ROUNDELS (no numeral) the DB glosses 'textile?'.  The")
w("    wool word MA-RU appears as a handful of syllabic lexemes.  There is NO")
w("    quantified textile ledger; the 'subsystem' is a NULL at the ideogram level")
w("    and a SMALL, roundel-confounded *164 signature at Khania. ***")
w()

# ---- Section 0: ENCODING ----
w(BAR)
w("0.  HOW CLOTH SIGNS ARE ENCODED  (verified on raw transliteratedWords/words)")
w(SUB)
w()
w("  rec['transliteratedWords'] = token list; rec['words'] = the glyph string;")
w("  rec['site'] = provenance; rec['support'] = document type; rec['translated-")
w("  Words'] sometimes carries the DB's tentative gloss.")
w()
w("  FOUR distinct textile encodings (none is a populated quantified ledger):")
w("   (A) TELA  -- GORILA cloth IDEOGRAM.  Tokens here: " +
  ", ".join(f"{f}({n})" for f, n in tela_forms.most_common()) + ".")
w("       Glyph: the TELA picture; ligatured forms TELA+KU (glyph U+10644+...) ,")
w("       TELA+*312.  bareN=0 -- it NEVER appears un-ligatured in this corpus.")
w("   (B) *164 -- glyph U+10650.  DB glosses KHWc2036 translatedWords=['textile?']")
w("       (note the '?': the database itself is unsure).  R378 reported *164 as a")
w("       Khania-enriched 'textile' signature.  Two USES: (b1) LOGOGRAPHIC -- the")
w(f"       whole token is '*164' ({n164_log}x, all bare single-sign roundels, NO")
w("       numeral); (b2) SYLLABIC -- the sign inside a word: " +
  ", ".join(f"{f}" for f in s164_syl_forms) + ".")
w("   (C) MA-RU -- LinB wool word ma-ru = 'wool' (TIER-3 LinB carry-over gloss).")
w("       Syllabic lexemes only: " +
  ", ".join(f"{f}({n})" for f, n in maru_forms.most_common()) + ".")
w("   (D) ABSENT: no LANA (wool ideogram), no *54, no *158/*160/*166 cloth signs.")
w("       The only cloth-range star-signs in the corpus are *82,*86,*118,*131,")
w("       *164; only *164 has any textile reading.")
w()
w("  ARTEFACT GUARD (R464): '*164' the SIGN is distinguished from a '*NNN' numeral")
w("  by the is_numeral() '*'-and-Latin guard; subscripts are normalised before any")
w("  digit test; a single-sign roundel is correctly read as carrying NO numeral.")
w()

# ---- Section 1: CENSUS ----
w(BAR)
w("1.  TEXTILE CENSUS  (the three layers, with sites / supports / quantities)")
w(SUB)
w()
w("  (A) TELA IDEOGRAM -- the cloth picture (bare or ligatured):")
w(f"      attestations: {sum(tela_forms.values())} tokens on "
  f"{len(tela_tablets)} document(s).")
w(f"      {'id':<10}{'site':<5}{'support':<10}{'token':<14}{'qty':>6}{'frac':>5}")
for e in tela_records:
    w(f"      {e['tid']:<10}{e['site']:<5}{e['sup']:<10}{e['tok']:<14}"
      f"{fmt_qty(e['qty']):>6}{('Y' if e['frac'] else ''):>5}")
w(f"      adjunct rollup: {dict(tela_adj_ct)}")
w()
w("  (B) *164 SIGN -- logographic (roundel) vs syllabic (in-word):")
w(f"      (b1) LOGOGRAPHIC '*164' tokens: {n164_log}")
w(f"           by support : {dict(s164_log_supports)}")
w(f"           by site    : {dict(s164_log_sites)}")
w(f"           carrying a following numeral: "
  f"{sum(1 for e in s164_log_records if e['qty'] is not None)} / {n164_log}")
w(f"           (single-sign roundels encode the commodity by the SEAL/roundel")
w("            itself; the numeral is the count of impressions, not a written")
w("            figure in the token stream -- so 0 written quantities is EXPECTED.)")
w(f"      (b2) SYLLABIC *164-in-word tokens: {len(s164_syl_records)}")
for e in s164_syl_records:
    w(f"           {e['tid']:<10}{e['site']:<5}{e['sup']:<14}{e['tok']}")
w()
w("  (C) MA-RU WOOL LEXEMES (LinB ma-ru = wool; TIER-3 phonetic gloss):")
w(f"      attestations: {sum(maru_forms.values())} tokens on "
  f"{len(maru_tablets)} document(s).")
w(f"      {'id':<10}{'site':<5}{'support':<14}{'token':<16}{'qty(next)':>9}")
for e in maru_records:
    w(f"      {e['tid']:<10}{e['site']:<5}{e['sup']:<14}{e['tok']:<16}"
      f"{fmt_qty(e['qty']):>9}")
w()

# ---- Section 2: SCALE ----
w(BAR)
w("2.  SCALE -- textile vs grain / oil / aromatic  (same numeral-run loader)")
w(SUB)
w()
w("  Recorded units / entries / tablets by commodity (fair comparison):")
w(f"    {'commodity':<22}{'units':>10}{'entries':>9}{'tablets':>9}")
w(f"    {'GRA (grain)':<22}{fmt_qty(gra_total):>10}{gra_n:>9}{gra_tab:>9}")
w(f"    {'OLE (oil)':<22}{fmt_qty(ole_total):>10}{ole_n:>9}{ole_tab:>9}")
w(f"    {'CYP (aromatic)':<22}{fmt_qty(cyp_total):>10}{cyp_n:>9}{cyp_tab:>9}")
w(f"    {'TELA (cloth ideogram)':<22}{fmt_qty(tela_units):>10}{tela_unit_n:>9}"
  f"{len(tela_tablets):>9}")
w(f"    {'MA-RU (wool lexeme)':<22}{fmt_qty(maru_units):>10}{maru_unit_n:>9}"
  f"{len(maru_tablets):>9}")
w(f"    {'*164 (roundel sign)':<22}{'0':>10}{0:>9}{len(s164_log_tablets):>9}"
  f"   (no written quantities)")
w()
w("  The textile IDEOGRAM records ~{tu} units across {te} entries -- against".format(
    tu=fmt_qty(tela_units), te=tela_unit_n))
w(f"  grain's {fmt_qty(gra_total)} and oil's {fmt_qty(ole_total)}, textile is")
w("  three-to-four ORDERS OF MAGNITUDE smaller.  Even the CYP aromatic specialty")
w(f"  (the previously SMALLEST subsystem, ~{fmt_qty(cyp_total)} units / {cyp_n} entries)")
w("  dwarfs textile.  There is no quantified textile ledger to speak of.")
w()

# ---- Section 3: KHANIA HUB BASELINE ----
w(BAR)
w("3.  THE 'KHANIA TEXTILE HUB' CLAIM (R378/R457) -- with a PROPER baseline")
w(SUB)
w()
w(f"  *164 logographic occurrences  : {n164_log}  (of which on roundels: "
  f"{n164_roundel})")
w(f"  ... at Khania                 : {kh164}  (= {100*kh164/n164_log:.0f}% of all "
  f"*164)" if n164_log else "")
w()
w("  Corpus denominators:")
w(f"    Khania documents            : {kh_docs} / {N_TOTAL} "
  f"({100*kh_docs/N_TOTAL:.0f}%)")
w(f"    Khania roundels             : {kh_roundels} / {N_ROUNDEL} all roundels "
  f"({100*kh_roundels/N_ROUNDEL:.0f}% of the roundel corpus)" if N_ROUNDEL else "")
w()
w("  (i) NAIVE baseline (vs uniform document share, the R378-style test):")
w(f"      expected *164 at KH ~ {exp_kh164_uniform:.2f}; observed {kh164} -> "
  f"x{kh164/exp_kh164_uniform:.1f}" if exp_kh164_uniform else "")
w(f"      hypergeometric enrichment p = {p164_uniform:.2e}  (LOOKS significant)")
w()
w("  (ii) HONEST baseline (vs ROUNDEL share -- controls for 'KH is the roundel")
w("       site'): *164 is a ROUNDEL phenomenon, and Khania owns "
  f"{100*kh_roundels/N_ROUNDEL:.0f}% of all roundels." if N_ROUNDEL else "")
w(f"      expected *164-roundels at KH ~ {exp_kh164_roundel:.2f}; observed {kh164}"
  f" -> x{kh164/exp_kh164_roundel:.2f}" if exp_kh164_roundel else "")
w(f"      hypergeometric enrichment p (roundel baseline) = {p164_roundel:.3f}  "
  f"({'NOT significant' if p164_roundel > 0.05 else 'significant'})")
w()
w("  >>> VERDICT [WEAK; largely roundel-confounded -- self-correction]:")
w("      *164 IS 100% Khania -- but Khania already supplies ~67% of the corpus's")
w("      roundels, and *164 is exclusively a single-sign roundel.  Conditioning")
w("      on the right denominator (roundels, not all documents) COLLAPSES the")
w(f"      naive enrichment from x{kh164/exp_kh164_uniform:.1f} (p~{p164_uniform:.0e}) to "
  f"x{kh164/exp_kh164_roundel:.2f} (p~{p164_roundel:.3f}).")
w("      I will NOT over-claim: at x1.5 the roundel-baseline tail is still")
w("      nominally significant (p=0.004, uncorrected, single test), so *164 is")
w("      MODESTLY over-represented at Khania even among roundels -- but the bulk")
w("      of the apparent 'textile hub' signal (the jump from ~1.7 to 13 expected")
w("      docs) is an ARTEFACT of Khania being the roundel-sealing centre, NOT a")
w("      textile-specific concentration.  Honest statement: Khania's roundel")
w(f"      administration carries a small *164 ('textile?') series of {kh164} roundels,")
w("      slightly above even its own roundel share -- real but modest, an order of")
w("      magnitude weaker than the document-baseline number implies, and resting")
w("      on the DB's hedged 'textile?' gloss.  N=13 single-sign roundels is NOT a")
w("      'textile hub'.")
w()

# ---- Section 4: CLOTH TYPES / LIGATURES ----
w(BAR)
w("4.  CLOTH TYPES / SUB-TYPING  (re-verified against R465, not inherited)")
w(SUB)
w()
w("  Does TELA take sub-type adjuncts (cloth grades/kinds) like CYP+D/E (R457)?")
w(f"  TELA ligature forms attested: {dict(tela_forms)}")
w("  -> TELA+KU and TELA+*312 -- TWO forms, ONE attestation each, on ONE tablet")
w("     (HT38).  This is EXACTLY R465's finding (TELA ligN=2, bareN=0, verdict")
w("     'too-small-N').  TWO singletons are NOT a sub-type paradigm: there is no")
w("     repeated cloth-grade series (contrast CYP+D x20 / CYP+E x14 at Khania,")
w("     R457).  TELA+KU's adjunct KU is a syllabogram (a processing/quality")
w("     abbreviation per the R465 family-(ii) reading); TELA+*312 fuses a star-")
w("     sign.  Both are family-(i/ii) adjuncts in the R465 grammar, but at N=1")
w("     each they carry NO distributional weight.  CLOTH SUB-TYPING: NULL.")
w()

# ---- Section 5: FUNCTION ----
w(BAR)
w("5.  FUNCTION -- production / tribute / luxury?  (co-occurrence, the few docs)")
w(SUB)
w()
w("  The textile material is too thin for a distributional function test; we read")
w("  the actual documents:")
w()
w("  (a) HT38 (the ONLY TELA-ideogram tablet, Haghia Triada) -- full content:")
w(f"      {tela_doc_ctx.get('HT38', [])}")
w("      A MIXED commodity list: a vessel (*403-VS), livestock (pig/CAP), an")
w("      *NNN dry-commodity (*554-*118), then TELA+KU 2 and TELA+*312 1 as the")
w("      LAST two line-items.  TELA here is a minor entry in an HT mixed-goods")
w("      tablet -- a PRODUCTION/inventory line, not its own register.")
w()
w("  (b) The wool documents (MA-RU lexemes):")
for tid in sorted(maru_doc_ctx):
    w(f"      {tid:<10}{maru_doc_ctx[tid]}")
w("      HT24a is the clearest WOOL record: KU-PA3-RI-JA + KI-MA-RU 6, MA-RU-ME")
w("      10 / 9.5 / 6 with numerals -- a list of wool(-worker?) entries by")
w("      person/place (KU-PA3-RI-JA, PA-SA-RI-JA = PN/toponyms).  This is the")
w("      closest thing to a textile-PRODUCTION ledger, but it is LEXICAL (ma-ru")
w("      words), not the TELA ideogram, and sits on ONE HT tablet.")
w()
w("  (c) *164 roundels (Khania): single-sign roundels are TRANSACTION TOKENS -- a")
w("      roundel records a quantity of a commodity handed over/received, the")
w("      commodity named by the single sign (*164='textile?').  So *164 functions")
w("      as a COMMODITY-IN-CIRCULATION marker in Khania's sealing administration,")
w("      consistent with cloth as a TRADED/redistributed good there -- but the")
w("      reading rests on the DB's tentative 'textile?' gloss for *164, NOT on any")
w("      internal LinA evidence (no co-text, no numeral, no ligature).")
w()
w("  CO-OCCURRENCE with PNs / commodities: TELA co-occurs (HT38) with VS/CAP/SUS/")
w("  *NNN -- the mixed-inventory basket, NOT a textile-specific cluster (R470")
w("  already found TELA does not cluster).  The wool lexemes co-occur with PNs")
w("  (KU-PA3-RI-JA etc.) on HT24a -- a personnel/produce list.  No tribute")
w("  vocabulary (no KU-RO total dedicated to cloth; HT117a's MA-RU is one name in")
w("  a long KI-RO/KU-RO personnel list, i.e. MA-RU there is a PERSON-name, not")
w("  wool).")
w()

# ---- BOTTOM LINE ----
w(BAR)
w("6.  BOTTOM LINE -- THE TEXTILE 'SUBSYSTEM' IS A DISCIPLINED NULL")
w(SUB)
w()
bl = (
    "The dedicated textile pass returns a DISCIPLINED NULL: Linear A has no "
    "populated textile subsystem comparable to grain, oil or even the small CYP "
    "aromatic register.  The cloth IDEOGRAM TELA occurs on a SINGLE tablet (HT38, "
    "Haghia Triada) as two one-off ligatures, TELA+KU (2) and TELA+*312 (1), with "
    "bareN=0 -- exactly R465's ligN=2 finding -- so there is NO TELA ledger and NO "
    "cloth sub-type paradigm (two singletons are not the CYP+D/CYP+E-style graded "
    "series of R457; CLOTH-SUB-TYPING = NULL).  The only other textile material is "
    "the star-sign *164, which the database itself glosses tentatively as "
    "'textile?': it appears " + str(n164_log + len(s164_syl_records)) + "x, of "
    "which " + str(n164_log) + " are BARE single-sign Khania roundels (carrying NO "
    "written numeral) and the rest are the sign used phonographically inside words "
    "(RA-*164-TI, *164-RI-DA) -- a logographic/syllabic homophony split (cf. R439 "
    "*301), not a quantified commodity.  In recorded VOLUME textile is three-to-"
    "four orders of magnitude below grain and oil and below even CYP; there is "
    "essentially nothing to weigh.  The much-cited 'Khania textile hub' (R378/R457) "
    "DOES NOT SURVIVE a proper baseline: *164 is 100% Khania, but Khania already "
    "supplies ~" + f"{100*kh_roundels/N_ROUNDEL:.0f}" + "% of the corpus's roundels "
    "and *164 is exclusively a single-sign roundel, so conditioning on the ROUNDEL "
    "denominator (not on all documents) COLLAPSES the enrichment from x" +
    f"{kh164/exp_kh164_uniform:.1f}" + " (document-baseline p~" + f"{p164_uniform:.0e}" +
    ") to x" + f"{kh164/exp_kh164_roundel:.1f}" + " (roundel-baseline p~" +
    f"{p164_roundel:.3f}" + "); *164 stays only MODESTLY over-represented at Khania "
    "even among roundels, so the bulk of the apparent 'hub' signal is an ARTEFACT "
    "of Khania being the roundel-sealing centre rather than a textile-specific "
    "concentration. "
    "The closest thing to textile PRODUCTION is lexical, not ideographic: the LinB "
    "wool word ma-ru (MA-RU/MA-RU-ME/KI-MA-RU) on HT24a, a short list of "
    "wool(-worker) entries by person/place on ONE HT tablet (and one MA-RU on "
    "HT117a is itself a PERSON-name in a personnel list, not wool). FUNCTIONALLY, "
    "what little exists points two ways -- TELA and ma-ru as MINOR line-items in HT "
    "mixed-inventory/personnel ledgers (production/inventory), and *164 as a "
    "commodity-in-circulation token in Khania's roundel-sealing administration "
    "(redistribution/trade) -- but both readings are thin and the Khania-trade one "
    "leans entirely on the DB's hedged 'textile?' gloss for *164. BOTTOM LINE: "
    "TELA/cloth is attested only a handful of times (TELA ideogram on 1 tablet; "
    "*164 on " + str(n164_log) + " Khania roundels; ma-ru lexemes on " +
    str(len(maru_tablets)) + " documents, only ONE (HT24a) a substantive wool "
    "record), far too "
    "few for a subsystem, and the Khania textile-hub claim rests on those " +
    str(kh164) + " single-sign roundels and dissolves into Khania's general "
    "roundel dominance once baselined. Textiles in this corpus are a NULL at the "
    "ideogram level and a small, roundel-confounded, DB-tentative *164 signature "
    "at Khania -- valuable as a clean negative result that closes the commodity-"
    "subsystem series (grain/oil/aromatic = real subsystems; textile = not)."
)
words = bl.split()
line = ""
for wd in words:
    if len(line) + len(wd) + 1 > 76:
        w(line); line = wd
    else:
        line = (line + " " + wd) if line else wd
if line:
    w(line)
w()
w(BAR)
w("END OF R480 REPORT")
w(BAR)


# =====================================================================
# EMIT
# =====================================================================
out_text = buf.getvalue()
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
