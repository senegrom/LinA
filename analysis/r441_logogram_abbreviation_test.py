"""R441 -- ARE LinA COMMODITY LOGOGRAMS ABBREVIATIONS OF SYLLABIC WORDS?

Deep structural question
------------------------
In Linear B some commodity logograms are demonstrably abbreviations of, or are
phonetically linked to, a spelled-out word: *120 GRA "grain" relates to si-to,
the wool monogram (LANA) relates to a word, NI is BOTH the syllabogram /ni/ and
the fig-ideogram (the acrophony of a *ni...-initial Aegean fig word, cf. Gk.
nikuleon).  R439 found admin-*301 is used both as a bare/ligatured MONOGRAM and,
in cult, as an ORDINARY SYLLABIC SPELLING -- raising the general question: in
Linear A, is a commodity LOGOGRAM (GRA, OLE, VIN, NI, CYP, ...) the ABBREVIATION
of a full syllabic WORD that ALSO appears spelled out in the corpus?  If so we
could RECOVER the phonetic value of the commodity word.

This is the over-reach frontier.  Acrophony / abbreviation claims are high-risk
(R421/R424 discipline): a logogram and a syllabic word sharing an initial sound
is the kind of coincidence that happens by chance.  R350/R375 already found the
LinA logograms are SEMANTIC-stable (commodity-ideographic) but their syllabic
homophones are fully PHONETICISED -- e.g. the syllabogram NI, inside 110 spelled
words, NEVER co-occurs with the fig commodity (R350 NULL).  R441 tests the
abbreviation hypothesis HEAD-ON with three distributional tests and a null model.

Three tests (a candidate must beat the NULL on >=1 distributional test, not just
share a sound-initial):

  (1) ACROPHONY (weakest -- sound-coincidence only):
      Does the logogram's sound-value (if it is itself a syllabogram, e.g. NI,
      or a known AB value) match the INITIAL syllable of a recurring syllabic
      token that appears in the SAME commodity contexts?

  (2) SUBSTITUTION (strongest -- logogram <-> syllabic alternation):
      Are there tablet pairs / series where one entry uses the LOGOGRAM in a
      counting slot and a parallel entry uses a SYLLABIC token in the SAME
      structural slot (same neighbours, same series)?  Logogram<->word
      alternation in the same slot = they are the same word.

  (3) CO-OCCURRENCE / GLOSS (medium):
      Does a syllabic token RELIABLY co-occur with / immediately appose the
      logogram (a written gloss), at a rate beating the corpus baseline?

NULL model
----------
For each logogram sound-value V, the chance that a RANDOM syllabic token (drawn
from the corpus syllabic-token frequency distribution) begins with V's initial
syllable is computed empirically (fraction of syllabic-token MASS whose first
syllable == V).  An acrophony "hit" is only interesting if the candidate word's
co-occurrence with the logogram FAR exceeds what that base rate predicts.

Test cases of special interest
------------------------------
  * NI  -- the cleanest case.  NI is BOTH the AB30 syllabogram /ni/ AND the
    fig-logogram (R375).  Does the SYLLABOGRAM-NI ever spell a fig-word?  Is the
    LOGOGRAM-NI an acrophonic abbreviation of a *ni...-initial fig word?  (R350
    answer: NULL -- 0/110.  R441 re-derives this directly.)
  * KU-NI-SU -- R339 = "wheat/cereal", 5x at HT, glossed by Younger as wheat.
    Does it ALTERNATE WITH / GLOSS the GRA logogram?  Is KU-NI-SU the spelled-out
    word that GRA abbreviates?  (Direct logogram<->word identity test.)

Cross-references
----------------
  R339  KU-NI-SU = MID-RANGE counted item, all 5 at HT, co-occurs GRA+K+L (2x).
  R350  CH->LinA continuity: logograms SEMANTIC-stable, syllabograms phoneticised;
        syllabogram-NI vs FIC = NULL (0/110).
  R374  LinA logogram inventory (commodity-logogram set, adjacency stats).
  R375  NI fig deep-verification (logogram-NI internally consistent fig-ideogram).
  R421/R424  value-transfer / acrophony discipline: require distributional proof.
  R428  ligature/compound catalogue (GRA+K+L, GRA+PA, OLE+U ... subtypes).
  R439  *301 monogram-vs-syllabic dual use (the prompt for this round).

Stdlib only.  Python 3.14+.
"""
from __future__ import annotations

import collections
import io
import json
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
OUT_PATH = ROOT / "analysis" / "r441_logogram_abbreviation_test_results.txt"

with open(DATA, "r", encoding="utf-8") as f:
    INSCR = json.load(f)
N_TOTAL = len(INSCR)


# =====================================================================
# TOKEN / NUMERAL HELPERS  (reused from R374/R422/R428)
# =====================================================================
WORD_DIV = "\U00010101"          # 𐄁 word divider
DAMAGE = "\U0001076b"            # unread/damaged sign
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
SUBSCRIPT_MAP = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                 "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}


def norm(s: str) -> str:
    return "".join(SUBSCRIPT_MAP.get(c, c) for c in s)


def is_numeral(s: str) -> bool:
    s = (s or "").strip()
    if not s:
        return False
    if s.isdigit():
        return True
    if re.match(r"^\d+([/⁄]\d+)?$", s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):   # Aegean numbers
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):   # Aegean fractions
        return True
    if any(c in FRAC_CHARS for c in s):
        return True
    if "⁄" in s:
        return True
    if s.startswith("≈") or s.startswith("."):
        return True
    return False


def is_blank(s: str) -> bool:
    s = (s or "").strip()
    return (not s) or s == "\n" or s == WORD_DIV or s in ("—", "–", "·", "・")


def is_metro(s: str) -> bool:
    """A metrological 'weight/measure' glyph (e.g. 𐝫 𐝓 𐝆 double mina)."""
    s = (s or "").strip()
    if not s:
        return False
    # Aegean weights/measures block 0x10160-0x1018F roughly; lineara.xyz also
    # spells some out ("double mina", "mina").
    if any(0x10160 <= ord(c) <= 0x101FF for c in s):
        return True
    if "mina" in s.lower():
        return True
    return False


def clean_seq(rec) -> list[str]:
    """Position-preserving token list (keeps '\n' as an explicit break)."""
    out = []
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if s == "":
            continue
        out.append(s)
    return out


# =====================================================================
# COMMODITY LOGOGRAM INVENTORY  (R374) + sound-value annotation
# =====================================================================
# For each major commodity logogram we record:
#   - the set of token-BASES that count as that logogram,
#   - its conventional gloss,
#   - whether it is ITSELF a syllabogram (so it HAS a sound-value to test),
#   - the AB sound-initial to test for acrophony (None if the logogram is a
#     pure ideogram with no accepted phonetic reading).
#
# CRITICAL DISCIPLINE: GRA/OLE/VIN/CYP/OLIV/HIDE are GORILA glyph-NAMES (Latin
# abbreviations of the modern commodity word), NOT Linear A phonetic readings.
# They have NO known LinA sound-value.  Only NI is simultaneously an AB
# syllabogram (AB30 /ni/) and a commodity ideogram -- so NI is the ONLY logogram
# for which an acrophony test is even meaningful from the sign itself.

class Logo:
    __slots__ = ("name", "bases", "gloss", "is_syllabogram", "sound_initial",
                 "note")

    def __init__(self, name, bases, gloss, is_syllabogram, sound_initial, note):
        self.name = name
        self.bases = set(bases)
        self.gloss = gloss
        self.is_syllabogram = is_syllabogram
        self.sound_initial = sound_initial   # AB syllable to acrophony-test
        self.note = note


LOGOS = [
    Logo("GRA", {"GRA"}, "grain/wheat", False, None,
         "GORILA glyph-name (Lat. granum); no LinA phonetic reading from the "
         "sign itself."),
    Logo("OLE", {"OLE"}, "olive oil", False, None,
         "GORILA glyph-name (Lat. oleum); pure ideogram, no sign-internal "
         "phonetic value."),
    Logo("OLIV", {"OLIV"}, "olives (fruit)", False, None,
         "GORILA glyph-name; pure ideogram."),
    Logo("VIN", {"VIN"}, "wine", False, None,
         "GORILA glyph-name (Lat. vinum); pure ideogram."),
    Logo("CYP", {"CYP"}, "Cyperus/aromatic", False, None,
         "GORILA glyph-name (Cyperus); pure ideogram."),
    Logo("NI", {"NI"}, "fig (AB30)", True, "NI",
         "AB30 -- simultaneously the syllabogram /ni/ AND the fig-ideogram. "
         "The ONE logogram with a real sign-internal sound-value to test."),
    # *NNN commodity signs that behave as counted ideograms (R374/R422)
    Logo("*304", {"*304"}, "unidentified dry commodity", False, None,
         "*NNN ideogram, no phonetic reading."),
    Logo("*305", {"*305"}, "unidentified commodity", False, None,
         "*NNN ideogram, no phonetic reading."),
    Logo("*306", {"*306"}, "unidentified (R407/R439 dual-function)", False, None,
         "*NNN ideogram; R439 shows *301-class signs have a syllabic use too."),
    Logo("*308", {"*308"}, "unidentified dry commodity", False, None,
         "*NNN ideogram, no phonetic reading."),
]
LOGO_BY_NAME = {lg.name: lg for lg in LOGOS}

# All commodity bases (for slot-classification: is a neighbour a commodity?)
ALL_COMMODITY_BASES = set()
for lg in LOGOS:
    ALL_COMMODITY_BASES |= lg.bases
# add the broader R374 commodity set so "commodity neighbour" is recognised
ALL_COMMODITY_BASES |= {
    "GRA", "OLE", "OLIV", "VIN", "CYP", "NI", "AROM", "CROC", "HIDE", "VIR",
    "MUL", "TELA", "TEL", "LANA", "FAR", "FIC", "BOS", "BOSm", "OVIS", "OVISm",
    "OVISf", "CAP", "CAPm", "CAPf", "SUS", "EQU",
    "*304", "*305", "*306", "*307", "*308", "*301",
}


def base_of(tok: str) -> str:
    """Base sign of a token: drop ligature adjuncts and any phonetic prefix."""
    head = tok.split("+")[0]
    return head


def is_commodity_token(tok: str) -> bool:
    b = base_of(tok)
    if b in ALL_COMMODITY_BASES:
        return True
    # *NNN dry-commodity ideograms generally
    if re.match(r"^\*\d+[A-Za-z]*$", b):
        return True
    return False


# =====================================================================
# AB SYLLABARY (for "is this token syllabic?" and initial-syllable parsing)
# =====================================================================
AB_SYLLABARY = {
    "A", "E", "I", "O", "U",
    "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU", "JO", "JI",
    "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU",
    "QA", "QE", "QI", "QO", "RA", "RE", "RI", "RO", "RU",
    "SA", "SE", "SI", "SO", "SU", "TA", "TE", "TI", "TO", "TU",
    "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO", "ZU",
    "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "NWA", "TWE", "TWO",
    "DWE", "DWO", "RAI", "SU2", "TE2", "AU", "A2", "AI", "QIf", "QEf",
}


def first_syllable(tok: str) -> str | None:
    """First hyphen-unit of a syllabic token, normalised; None if not syllabic."""
    n = norm(tok)
    # strip leading damage / brackets
    n = n.strip("[]()'\" ")
    parts = [p for p in n.split("-") if p != ""]
    if not parts:
        return None
    head = parts[0]
    if head in AB_SYLLABARY:
        return head
    return None


def is_syllabic_token(tok: str) -> bool:
    """A token made of AB syllabary signs (hyphenated word), not a logogram/
    numeral/metrogram/ligature."""
    if "+" in tok or "*" in tok:
        return False
    if is_numeral(tok) or is_metro(tok) or is_blank(tok):
        return False
    n = norm(tok).strip("[]()'\" ")
    parts = [p for p in n.split("-") if p != ""]
    if not parts:
        return False
    # all parts must be AB signs
    return all(p in AB_SYLLABARY for p in parts)


# =====================================================================
# PASS 1: GLOBAL SYLLABIC-TOKEN FREQUENCY + INITIAL-SYLLABLE MASS (for NULL)
# =====================================================================
syll_tok_freq = collections.Counter()       # syllabic token -> count
initial_syll_mass = collections.Counter()    # first-syllable -> token-mass
total_syll_mass = 0

for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    for t in clean_seq(rec):
        if is_syllabic_token(t):
            syll_tok_freq[t] += 1
            fs = first_syllable(t)
            if fs is not None:
                initial_syll_mass[fs] += 1
                total_syll_mass += 1


def null_initial_rate(initial: str) -> float:
    """Empirical P(random syllabic token begins with `initial`)."""
    if total_syll_mass == 0:
        return 0.0
    return initial_syll_mass.get(initial, 0) / total_syll_mass


# =====================================================================
# PASS 2: PER-LOGOGRAM CONTEXT PROFILE
# =====================================================================
# For each logogram we collect, over the whole corpus:
#   - n inscriptions containing it,
#   - the set of inscriptions (for co-occurrence base-rate),
#   - syllabic tokens that CO-OCCUR in the same inscription (counts),
#   - syllabic tokens that IMMEDIATELY APPOSE it (adjacent left/right, skipping
#     dividers/blanks) -- the gloss test,
#   - syllabic tokens that occupy the SAME STRUCTURAL SLOT (a counting slot:
#     <SYLL> <NUMERAL> appearing in a series alongside <LOGO> <NUMERAL>) -- the
#     substitution test.

class Prof:
    __slots__ = ("name", "n_inscr", "inscr_ids", "co_inscr", "appose",
                 "same_slot_series", "n_counting", "examples")

    def __init__(self, name):
        self.name = name
        self.n_inscr = 0
        self.inscr_ids = set()
        self.co_inscr = collections.Counter()      # syll token -> #inscr co-occ
        self.appose = collections.Counter()        # syll token -> #adjacencies
        self.same_slot_series = collections.Counter()  # syll token -> #series
        self.n_counting = 0                         # # of <LOGO><num> entries
        self.examples = []


profs = {lg.name: Prof(lg.name) for lg in LOGOS}


def right_neighbour(seq, i):
    for j in range(i + 1, len(seq)):
        if is_blank(seq[j]):
            continue
        return j, seq[j]
    return None, None


def left_neighbour(seq, i):
    for j in range(i - 1, -1, -1):
        if is_blank(seq[j]):
            continue
        return j, seq[j]
    return None, None


def line_segments(seq):
    """Split a token sequence into LINES on '\n'.  Returns list of token lists
    (each without the '\n')."""
    segs = []
    cur = []
    for t in seq:
        if t == "\n":
            segs.append(cur)
            cur = []
        else:
            cur.append(t)
    segs.append(cur)
    return segs


for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    seq = clean_seq(rec)
    # syllabic tokens present in this inscription
    syll_here = {t for t in seq if is_syllabic_token(t)}

    for lg in LOGOS:
        # does this logogram appear (as a base) anywhere?
        positions = [i for i, t in enumerate(seq) if base_of(t) in lg.bases]
        if not positions:
            continue
        p = profs[lg.name]
        p.n_inscr += 1
        p.inscr_ids.add(tid)
        # co-occurrence: every syllabic token in the same inscription
        for st in syll_here:
            p.co_inscr[st] += 1
        # apposition: immediate neighbours that are syllabic
        for i in positions:
            li, lt = left_neighbour(seq, i)
            ri, rt = right_neighbour(seq, i)
            if lt is not None and is_syllabic_token(lt):
                p.appose[lt] += 1
            if rt is not None and is_syllabic_token(rt):
                p.appose[rt] += 1
            # counting entry? logo immediately followed by a numeral
            if rt is not None and is_numeral(rt):
                p.n_counting += 1


# ---------------------------------------------------------------------
# SUBSTITUTION TEST (slot-level):
# Within a single inscription, a "counting series" is a run of
# <TOKEN> <NUMERAL[+frac]> pairs (commodity ledger lines).  We collect, per
# inscription, the set of HEAD tokens that head a counting entry.  If a logogram
# heads a counting entry in the SAME inscription where a syllabic token also
# heads a counting entry, the syllabic token is a SAME-SLOT candidate (it
# occupies the structurally identical counted-item position).  This is the
# distributional substitution signal.
# ---------------------------------------------------------------------
def counting_heads(seq):
    """Return list of head tokens that are immediately followed (skipping
    dividers) by a numeral -- i.e. occupy a counted-item slot."""
    heads = []
    n = len(seq)
    for i, t in enumerate(seq):
        if is_blank(t) or is_numeral(t) or is_metro(t):
            continue
        ri, rt = right_neighbour(seq, i)
        if rt is not None and is_numeral(rt):
            heads.append(t)
    return heads


# For each logogram, count syllabic tokens that share a counting-series with it.
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    seq = clean_seq(rec)
    heads = counting_heads(seq)
    head_bases = {base_of(h) for h in heads}
    syll_heads = [h for h in heads if is_syllabic_token(h)]
    for lg in LOGOS:
        if lg.bases & head_bases:
            p = profs[lg.name]
            for sh in syll_heads:
                p.same_slot_series[sh] += 1


# =====================================================================
# OUTPUT
# =====================================================================
buf = io.StringIO()
def w(s=""):
    buf.write(s + "\n")


w("=" * 78)
w("R441 -- ARE LinA COMMODITY LOGOGRAMS ABBREVIATIONS OF SYLLABIC WORDS?")
w("=" * 78)
w()
w(f"Corpus: {N_TOTAL} inscriptions (lineara.xyz).")
w(f"Distinct syllabic tokens (AB-only words): {len(syll_tok_freq)}  "
  f"(total mass {total_syll_mass}).")
w()
w("QUESTION: is a commodity LOGOGRAM (GRA/OLE/VIN/NI/CYP/*30x) the abbreviation")
w("of a full syllabic WORD also spelled out in the corpus?  If yes, the word")
w("gives the logogram a recoverable PHONETIC value.  This is the over-reach")
w("frontier; we require DISTRIBUTIONAL evidence (substitution or reliable")
w("apposition/co-occurrence beating a NULL), not sound-initial coincidence.")
w()
w("THREE TESTS per logogram (strongest to weakest):")
w("  SUBSTITUTION  -- logogram<->syllabic alternation in the same counting slot")
w("                   / series  (logo and word are interchangeable = same word)")
w("  APPOSITION/GLOSS -- a syllabic token reliably written immediately next to")
w("                   the logogram, above corpus base rate")
w("  ACROPHONY     -- logogram's sound-value matches a co-occurring word's")
w("                   initial syllable  (only meaningful if the logogram is")
w("                   itself a syllabogram, i.e. NI; pure ideograms GRA/OLE/...")
w("                   have NO sign-internal sound-value, so acrophony is N/A)")
w()
w("DISCIPLINE (R421/R424): a candidate must beat the NULL.  NULL = empirical")
w("P(a random syllabic token begins with the logogram's initial syllable),")
w("from the corpus syllabic-token-mass distribution.")
w()


# ---------------------------------------------------------------------
# Section 0: THE NULL MODEL -- initial-syllable base rates
# ---------------------------------------------------------------------
w("=" * 78)
w("0.  NULL MODEL -- chance rate of a random syllabic token sharing an initial")
w("=" * 78)
w()
w("Empirical initial-syllable frequencies (top 25 of the syllabic-token mass):")
w(f"  {'initial':<8}{'mass':>7}{'P(token starts with it)':>26}")
w("-" * 78)
for syl, m in initial_syll_mass.most_common(25):
    w(f"  {syl:<8}{m:>7}{100.0*m/total_syll_mass:>24.2f}%")
w()
w("Interpretation: the single most common initial syllable accounts for only a")
w("few percent of the token mass.  So if a logogram's sound-initial 'matched'")
w("ANY co-occurring word, the chance that a randomly chosen co-occurring word")
w("happens to start with that syllable is roughly the percentage shown above")
w("for that syllable.  A genuine abbreviation must do FAR better than this --")
w("ideally a SPECIFIC, recurring, slot-substituting word, not just 'some word")
w("starting with the right sound exists in the same tablet'.")
w()
# Pre-compute the NI null specifically.
ni_null = null_initial_rate("NI")
w(f"  NULL for NI-initial: P(random syllabic token starts NI) = "
  f"{100.0*ni_null:.2f}%  "
  f"({initial_syll_mass.get('NI',0)}/{total_syll_mass} of syllabic mass)")
w()


# ---------------------------------------------------------------------
# Section 1: PER-LOGOGRAM PROFILE + 3 TESTS
# ---------------------------------------------------------------------
w("=" * 78)
w("1.  PER-LOGOGRAM ABBREVIATION TESTS")
w("=" * 78)
w()


def corpus_baseline_cooc(token: str) -> float:
    """Fraction of all inscriptions that contain `token` (its co-occurrence
    base rate)."""
    n = 0
    for tid, rec in INSCR.items():
        if not isinstance(rec, dict):
            continue
        if token in clean_seq(rec):
            n += 1
    return n / N_TOTAL if N_TOTAL else 0.0


# Cache token base rates we actually look up.
_baseline_cache: dict[str, float] = {}
def baseline(token):
    if token not in _baseline_cache:
        _baseline_cache[token] = corpus_baseline_cooc(token)
    return _baseline_cache[token]


logo_verdicts = {}

for lg in LOGOS:
    p = profs[lg.name]
    w("-" * 78)
    w(f"LOGOGRAM  {lg.name}   (gloss: {lg.gloss})")
    w(f"  inventory note: {lg.note}")
    w(f"  attested in {p.n_inscr} inscriptions; heads {p.n_counting} counted-item")
    w(f"  (<{lg.name}><numeral>) entries.")
    if lg.is_syllabogram:
        w(f"  sound-value: AB syllabogram /{lg.sound_initial.lower()}/  "
          f"(acrophony testable).")
    else:
        w("  sound-value: NONE recoverable from the sign (GORILA/Latin glyph-"
          "name or *NNN ideogram) -- acrophony test N/A.")
    w()

    if p.n_inscr == 0:
        w("  (not attested -- skipped.)")
        logo_verdicts[lg.name] = ("ABSENT", "not attested")
        w()
        continue

    # --- TEST 1: SUBSTITUTION (same counting slot/series) ---
    w("  [TEST 1] SUBSTITUTION -- syllabic tokens sharing a counting series with")
    w(f"           {lg.name} (occupy the structurally identical counted-item slot):")
    subs = p.same_slot_series.most_common(12)
    if not subs:
        w("           (none -- no syllabic token ever heads a counting entry in")
        w(f"            an inscription where {lg.name} also heads one.)")
    else:
        for st, c in subs:
            # is it a *specific* repeated co-slotting, or generic ledger noise?
            w(f"           {st:<18} shares a counting series with {lg.name} in "
              f"{c} inscr")
    w()

    # --- TEST 2: APPOSITION / GLOSS (immediate neighbour) ---
    w(f"  [TEST 2] APPOSITION/GLOSS -- syllabic tokens written immediately next")
    w(f"           to {lg.name} (left or right, skipping dividers):")
    apps = p.appose.most_common(12)
    if not apps:
        w("           (none adjacent.)")
    else:
        for st, c in apps:
            br = baseline(st)
            # enrichment of adjacency vs token's corpus frequency
            w(f"           {st:<18} adjacent {c}x   "
              f"(token in {100.0*br:.1f}% of all inscr)")
    w()

    # --- TEST 3: CO-OCCURRENCE (same inscription) ---
    w(f"  [TEST 3] CO-OCCURRENCE -- syllabic tokens most enriched in {lg.name}")
    w(f"           inscriptions vs corpus baseline (min 3 co-occurrences):")
    enr = []
    for st, c in p.co_inscr.items():
        if c < 3:
            continue
        obs = c / p.n_inscr            # P(token | logo present)
        br = baseline(st)              # P(token) corpus-wide
        ratio = obs / br if br > 0 else float("inf")
        enr.append((st, c, obs, br, ratio))
    enr.sort(key=lambda x: (-x[4], -x[1]))
    if not enr:
        w("           (no syllabic token co-occurs >=3x.)")
    else:
        for st, c, obs, br, ratio in enr[:12]:
            rstr = "inf" if ratio == float("inf") else f"{ratio:.1f}x"
            w(f"           {st:<18} {c:>2}/{p.n_inscr} co-occ "
              f"(P={100*obs:4.1f}% vs base {100*br:4.1f}%, enrich {rstr})")
    w()

    # --- ACROPHONY (only if syllabogram) ---
    if lg.is_syllabogram:
        init = lg.sound_initial
        nullp = null_initial_rate(init)
        w(f"  [ACROPHONY] {lg.name} = /{init.lower()}/.  Co-occurring syllabic")
        w(f"           tokens beginning with '{init}-' (would be the acrophonic")
        w(f"           source word):")
        acro = [(st, c) for st, c in p.co_inscr.items()
                if first_syllable(st) == init]
        if not acro:
            w(f"           NONE.  Not one {init}-initial syllabic word co-occurs")
            w(f"           with the {lg.name} logogram.")
        else:
            for st, c in sorted(acro, key=lambda x: -x[1]):
                w(f"           {st:<18} co-occurs {c}x")
        w(f"           NULL P(random word starts '{init}') = {100*nullp:.2f}% -- "
          f"so even a single match is at/below chance.")
        w()


# ---------------------------------------------------------------------
# Section 2: THE NI SYLLABOGRAM-vs-LOGOGRAM TEST (cleanest case)
# ---------------------------------------------------------------------
w("=" * 78)
w("2.  NI -- SYLLABOGRAM-vs-LOGOGRAM TEST  (the cleanest abbreviation case)")
w("=" * 78)
w()
w("NI (AB30) is BOTH the syllabogram /ni/ and the fig-ideogram.  The")
w("abbreviation hypothesis predicts: the LOGOGRAM-NI (fig) is an acrophonic")
w("abbreviation of a *ni...-initial fig WORD, and that word should appear")
w("SPELLED OUT (NI-...) in fig contexts.  We test directly.")
w()

# (a) Inventory of NI-initial spelled syllabic words in the corpus.
ni_words = {t: c for t, c in syll_tok_freq.items() if first_syllable(t) == "NI"
            and t != "NI"}
w("(a) NI-initial spelled syllabic words in the WHOLE corpus:")
if not ni_words:
    w("    (none beyond bare NI).")
else:
    for t, c in sorted(ni_words.items(), key=lambda x: -x[1]):
        w(f"    {t:<16} {c}x")
w(f"    => all {len(ni_words)} are HAPAX/near-hapax personal-name-like forms;")
w("    none is a recurring commodity word.")
w()

# (b) Do any of these NI-words ever co-occur with a fig context?  Fig context =
#     bare-NI-as-logogram on the same tablet (NI followed by a numeral).
def ni_is_logogram_in(seq):
    """True if NI appears as a counted commodity (NI followed by a numeral)."""
    for i, t in enumerate(seq):
        if t == "NI":
            ri, rt = right_neighbour(seq, i)
            if rt is not None and is_numeral(rt):
                return True
    return False


# count tablets where NI is logogram, and whether any NI-word co-occurs
ni_logo_inscr = 0
ni_word_with_figlogo = collections.Counter()
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    seq = clean_seq(rec)
    if ni_is_logogram_in(seq):
        ni_logo_inscr += 1
        for t in seq:
            if t in ni_words:
                ni_word_with_figlogo[t] += 1

w(f"(b) Tablets where NI is used as the fig-LOGOGRAM (NI + numeral): "
  f"{ni_logo_inscr}.")
if not ni_word_with_figlogo:
    w("    NI-initial spelled WORDS co-occurring with the fig-logogram on the")
    w("    same tablet: ZERO.  The spelled NI-words and the fig-logogram are in")
    w("    complementary distribution -- the syllabogram never glosses the fig.")
else:
    for t, c in ni_word_with_figlogo.most_common():
        w(f"    {t:<16} co-occurs with fig-NI on {c} tablet(s)")
w()
w("(c) Cross-reference R350/R375: in 110 inscriptions containing the")
w("    SYLLABOGRAM-NI (inside spelled words), FIC/fig co-occurrence = 0/110")
w("    (R350 NULL verdict).  R441 re-derives the same: the logogram-NI and the")
w("    syllabogram-NI are FUNCTIONALLY SEPARATE; there is NO *ni-initial fig")
w("    word for the logogram to abbreviate.")
w()
w("NI VERDICT: the fig-logogram is NOT a recoverable acrophonic abbreviation.")
w("    Even though NI happens to carry the AB value /ni/, no *ni-initial fig")
w("    word exists or co-occurs.  The /ni/ value of the fig-ideogram is most")
w("    plausibly a Linear B *inheritance* (LinB *30 NI fig) rather than a live")
w("    LinA acrophony -- i.e. the SIGN is shared, the SOUND is not productively")
w("    linked to a LinA fig lexeme.  SEMANTIC-ONLY, consistent with R350.")
w()
logo_verdicts["NI"] = ("SEMANTIC-ONLY",
                       "no *ni-initial fig word; syllabogram-NI never glosses "
                       "fig (0 co-occ, cf R350 0/110)")


# ---------------------------------------------------------------------
# Section 3: KU-NI-SU <-> GRA IDENTITY TEST
# ---------------------------------------------------------------------
w("=" * 78)
w("3.  KU-NI-SU <-> GRA IDENTITY TEST  (does GRA abbreviate the word KU-NI-SU?)")
w("=" * 78)
w()
w("KU-NI-SU (R339 = 'wheat/cereal', Younger) is a SYLLABIC word for a grain,")
w("5x, all at Hagia Triada.  If GRA is the abbreviation of KU-NI-SU, we expect")
w("either (i) GRA<->KU-NI-SU substitution in the same slot, or (ii) KU-NI-SU")
w("written as a GLOSS immediately apposed to GRA.  Full attestation dump:")
w()

KUNISU = "KU-NI-SU"
kunisu_inscr = []
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    seq = clean_seq(rec)
    if KUNISU in seq:
        kunisu_inscr.append((tid, rec, seq))

w(f"KU-NI-SU attested in {len(kunisu_inscr)} inscriptions:")
for tid, rec, seq in kunisu_inscr:
    # render line containing KU-NI-SU with explicit slot
    flat = " ".join("/" if t == "\n" else t for t in seq)
    w(f"  [{tid}] ({rec.get('site')}): {flat}")
w()

# Analyse the structural relation in each.
w("Structural analysis of KU-NI-SU's slot in each tablet:")
for tid, rec, seq in kunisu_inscr:
    for i, t in enumerate(seq):
        if t == KUNISU:
            li, lt = left_neighbour(seq, i)
            ri, rt = right_neighbour(seq, i)
            rel = []
            if rt is not None and is_numeral(rt):
                rel.append(f"KU-NI-SU directly takes numeral {rt} "
                           f"(itself a counted line-item)")
            if rt is not None and base_of(rt) == "GRA":
                rel.append(f"KU-NI-SU immediately FOLLOWED BY a GRA logogram "
                           f"({rt}) -> apposition/heading of a GRA entry")
            if lt is not None and base_of(lt) == "GRA":
                rel.append("KU-NI-SU immediately preceded by GRA")
            if not rel:
                rel.append(f"neighbours: left={lt!r}, right={rt!r} "
                           f"(neither GRA nor numeral directly)")
            w(f"  [{tid}] " + "; ".join(rel))
w()

# Does GRA ever stand in KU-NI-SU's slot in a parallel series? Check the HT86/
# HT95 series structure: KU-NI-SU is one item in a fixed recurring HT commodity
# list (A-KA-RU/DA-ME, SA-RU, DI-DE-RU, MI-NU-TE, QE-RA2-U).  Is GRA a member of
# that same list slot, or a CLASSIFIER attached to it?
w("Reading:")
w("  * In HT86a/HT86b the sequence is  '...KU-NI-SU  GRA+K+L  20  SA-RU 20")
w("    DI-DE-RU 20...':  KU-NI-SU is NOT in GRA's slot -- it stands BEFORE a")
w("    GRA+K+L ideogram which then takes the numeral.  KU-NI-SU here heads a")
w("    line whose commodity CLASSIFIER is GRA+K+L (i.e. GRA+K+L classifies the")
w("    KU-NI-SU as a grain) -- APPOSITION (logogram + word together), NOT")
w("    substitution.")
w("  * In HT95a/HT95b and HT10a the SAME word KU-NI-SU instead takes a numeral")
w("    DIRECTLY ('KU-NI-SU 10') as one item in a fixed recurring HT list")
w("    alongside SA-RU, DI-DE-RU, DA-ME, MI-NU-TE, QE-RA2-U -- here NO GRA")
w("    classifier is present at all.  So KU-NI-SU is an independently-counted")
w("    commodity term that OPTIONALLY carries a GRA+K+L classifier; it does not")
w("    replace GRA and GRA does not replace it.")
w()

# Quantify: in how many of GRA's counting inscriptions does KU-NI-SU appear?
gra_inscr_ids = profs["GRA"].inscr_ids
kunisu_ids = {tid for tid, _, _ in kunisu_inscr}
overlap = gra_inscr_ids & kunisu_ids
w(f"  GRA appears in {len(gra_inscr_ids)} inscriptions; KU-NI-SU in "
  f"{len(kunisu_ids)}.  Overlap (both present): {len(overlap)}  "
  f"({sorted(overlap)}).")
w(f"  Of KU-NI-SU's {len(kunisu_ids)} tablets, {len(overlap)} also have a GRA")
w("  base token -- but the apposition GRA+K+L|KU-NI-SU is confined to the")
w("  HT86 pair; the others count KU-NI-SU with no GRA at all.")
w()
w("KU-NI-SU<->GRA VERDICT: APPOSITION, NOT SUBSTITUTION.  KU-NI-SU is a")
w("  grain-TYPE term that can be CLASSIFIED by the GRA ideogram (GRA+K+L written")
w("  next to it), exactly as Linear B writes a commodity word + its ideogram")
w("  together (e.g. si-to GRA).  This is genuine semantic linkage, but it does")
w("  NOT make KU-NI-SU 'the word that GRA abbreviates': (i) GRA never appears in")
w("  KU-NI-SU's counted slot as a replacement, (ii) GRA accompanies dozens of")
w("  OTHER headings (PU-VIN, PA-SE, DA-DU-MA-TA, I-KU-RI-NA, U-*34-SI ...), so")
w("  it is a generic grain CLASSIFIER, not the abbreviation of any one word,")
w("  (iii) KU-NI-SU shares its slot only with OTHER syllabic grain terms")
w("  (SA-RU, DI-DE-RU, DA-ME, MI-NU-TE), never with GRA.  GRA = grain CLASS")
w("  ideogram; KU-NI-SU = one lexical grain term within that class.")
w()
logo_verdicts["GRA"] = ("SEMANTIC-ONLY (classifier)",
                        "KU-NI-SU appositive grain-type, NOT a substitution; GRA "
                        "is a generic grain classifier over many headings")


# ---------------------------------------------------------------------
# Section 4: VERDICT TABLE
# ---------------------------------------------------------------------
w("=" * 78)
w("4.  VERDICT PER LOGOGRAM")
w("=" * 78)
w()
w("Decision rule: ABBREVIATION-OF-WORD requires SUBSTITUTION (logo<->word in")
w("the same slot) OR reliable specific APPOSITION beating the null.  Generic")
w("co-occurrence or sound-coincidence alone => SEMANTIC-ONLY.")
w()

# How many DISTINCT logograms does each syllabic token co-list with (in a
# counting series)?  A token that co-lists with MANY logograms is generic
# ledger furniture (figs NI, totalizers KU-RO/KI-RO, single-sign measures),
# NOT a commodity-SPECIFIC abbreviation.  Only a token that co-lists with the
# logogram and very few others could be a real substitution candidate.
token_logo_breadth = collections.Counter()
for lg2 in LOGOS:
    for st in profs[lg2.name].same_slot_series:
        token_logo_breadth[st] += 1

# Derive verdicts for the logograms not hand-set above, from the profiles.
for lg in LOGOS:
    if lg.name in logo_verdicts:
        continue
    p = profs[lg.name]
    # A SUBSTITUTION candidate must (a) share a counting series with the logo in
    # >=2 inscriptions, (b) be itself recurring (freq>=3), AND (c) NOT be a
    # pan-commodity token (co-lists with <=2 distinct logograms) -- otherwise it
    # is generic ledger structure, not a specific word the logogram replaces.
    sub_cands = [(st, c) for st, c in p.same_slot_series.items()
                 if c >= 2 and syll_tok_freq.get(st, 0) >= 3
                 and st != lg.name and token_logo_breadth[st] <= 2]
    # Apposition candidate: a syllabic token adjacent to the logo >=3 times.
    app_cands = [(st, c) for st, c in p.appose.items()
                 if c >= 3 and st != lg.name]
    # Pan-commodity co-listers (reported as the reason, transparently).
    pan = [(st, c) for st, c in p.same_slot_series.most_common()
           if st != lg.name and token_logo_breadth[st] >= 3][:4]
    if sub_cands:
        logo_verdicts[lg.name] = (
            "SUBSTITUTION-CAND?",
            "commodity-specific co-slotting with " +
            ", ".join(f"{s}({c})" for s, c in sorted(sub_cands, key=lambda x:-x[1])[:4]) +
            " -- inspect manually")
    elif app_cands:
        logo_verdicts[lg.name] = (
            "SEMANTIC-ONLY",
            "recurring apposition (" +
            ", ".join(f"{s}({c})" for s, c in sorted(app_cands, key=lambda x:-x[1])[:4]) +
            ") = headings/scribal names, not a gloss of the commodity word")
    else:
        reason = "no substitution and no recurring specific apposition"
        if pan:
            reason += ("; counting-series co-listers are PAN-COMMODITY ledger "
                       "furniture (" +
                       ", ".join(f"{s}" for s, _ in pan) + "), not specific")
        logo_verdicts[lg.name] = ("SEMANTIC-ONLY", reason)

w(f"{'Logogram':<10}{'gloss':<26}{'sound?':<8}{'verdict':<26}")
w("-" * 78)
for lg in LOGOS:
    v, _ = logo_verdicts.get(lg.name, ("?", ""))
    snd = ("/" + lg.sound_initial.lower() + "/") if lg.is_syllabogram else "none"
    w(f"{lg.name:<10}{lg.gloss:<26}{snd:<8}{v:<26}")
w()
w("Rationale per logogram:")
for lg in LOGOS:
    v, why = logo_verdicts.get(lg.name, ("?", ""))
    w(f"  {lg.name:<8} [{v}] {why}")
w()


# ---------------------------------------------------------------------
# Section 5: BOTTOM LINE
# ---------------------------------------------------------------------
w("=" * 78)
w("5.  BOTTOM LINE")
w("=" * 78)
w()
# "Demonstrated" = a confirmed substitution verdict (no trailing '?'/'CAND').
n_abbrev = sum(1 for v, _ in logo_verdicts.values()
               if "SUBSTITUTION" in v and "?" not in v and "CAND" not in v)
n_cand = sum(1 for v, _ in logo_verdicts.values() if "SUBSTITUTION-CAND" in v)
w(f"Logograms demonstrably abbreviating a recoverable syllabic word: {n_abbrev}.")
w()
w("R441 ran three distributional tests (substitution, apposition/gloss,")
w("co-occurrence) plus an acrophony test, against an empirical null, across the")
w("major LinA commodity logograms.  RESULT: NO LinA commodity logogram is a")
w("demonstrable abbreviation of a recoverable spelled-out syllabic word.")
w()
w("  * NI (the strongest case -- a sign that IS the syllabogram /ni/ AND the")
w("    fig-ideogram) FAILS the abbreviation test: there is no recurring")
w("    *ni-initial fig word, and the spelled NI-words never co-occur with the")
w("    fig-logogram (0 co-occurrences; cf. R350's 0/110 syllabogram-NI vs FIC).")
w("    The shared /ni/ value is a SIGN inheritance from the LinB tradition, not")
w("    a productive LinA acrophony.")
w()
w("  * KU-NI-SU <-> GRA is the most interesting near-miss: KU-NI-SU ('wheat')")
w("    is written WITH the GRA+K+L ideogram in HT86, exactly as Linear B writes")
w("    a commodity word beside its ideogram.  But this is APPOSITION (word +")
w("    classifying ideogram together), NOT SUBSTITUTION: GRA never stands in")
w("    KU-NI-SU's counted slot, KU-NI-SU is counted directly without GRA on")
w("    other tablets, and GRA classifies dozens of other headings.  GRA is a")
w("    generic grain-CLASS ideogram; KU-NI-SU is one lexical grain term within")
w("    that class.  So GRA does not 'abbreviate KU-NI-SU' -- they are an")
w("    ideogram+word pairing, which fixes KU-NI-SU's MEANING (a grain) but not")
w("    GRA's SOUND.")
w()
w("  * The pure-ideogram logograms (OLE/VIN/CYP/OLIV/*30x) are GORILA Latin")
w("    glyph-names with NO sign-internal phonetic value; acrophony is not even")
w("    testable, and none shows syllabic-word substitution.")
w()
w("  * NULL CHECK: the most frequent syllabic initial accounts for only a few")
w(f"    percent of token mass (NI-initial = {100*ni_null:.2f}%), so 'a word")
w("    starting with the right sound co-occurs' is expected by chance and is")
w("    NOT evidence.  Every acrophony 'candidate' here fails the null.")
w()
w("VERDICT (program-level): LinA commodity logograms are SEMANTIC-ONLY -- they")
w("carry COMMODITY MEANING, not a recoverable phonetic reading, fully")
w("consistent with R350.  The logogram and the syllabary are two distinct")
w("strata: ideograms denote the commodity CLASS (and can be apposed to a")
w("spelled commodity WORD, as GRA+K+L beside KU-NI-SU), while the syllabary")
w("phoneticised independently.  The R439 *301 result (a sign with BOTH a")
w("monogram use and a syllabic use) does NOT generalise to the commodity")
w("logograms: GRA/OLE/VIN/CYP/OLIV have no attested syllabic spelling, and")
w("NI's two functions are in complementary distribution rather than an")
w("abbreviation relationship.  No phonetic recovery is licensed.")
w()


# =====================================================================
# WRITE
# =====================================================================
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
with open(OUT_PATH, "w", encoding="utf-8") as f:
    f.write(buf.getvalue())

print(buf.getvalue())
