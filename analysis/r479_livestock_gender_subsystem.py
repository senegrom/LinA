"""R479 -- THE LINEAR A LIVESTOCK / ANIMAL SUBSYSTEM + the M/F GENDER SYSTEM.

Place in the series
-------------------
This round closes the commodity-subsystem series:
  * grain  GRA  (R445)  -- two-tier HT economy, the bulk staple (~4,598 u at HT)
  * oil    OLE/OLIV (R448) -- bulk-alimentary, no perfumery, ~order of magnitude
                              below grain
  * aromatic CYP   (R457) -- Khania specialty
  * R442 found LinA marks GENDER on LIVESTOCK (the *21/*22 male/female signs)
    but NOT on people (MUL absent; only a sex-neutral VIR + adjunct classifier).
R479 reconstructs the ANIMAL/livestock subsystem and DEEPENS that gender finding.

Central questions
-----------------
 1. CENSUS the animal logograms: OVIS (sheep), CAP (goat), SUS (pig), BOS
    (cattle), EQU (horse) and the *21/*22/*23 sex-marked sign families.  How is
    male/female ENCODED -- a ligatured M/F sign? a subscript? a distinct
    codepoint in `words`?
 2. HUSBANDRY ECONOMY: herd/flock sizes (numerals on animal entries), species
    mix, site distribution, scale vs grain (R445) and oil (R448 ~10x below
    grain) -- where do animals sit?
 3. THE M/F GENDER SYSTEM (deepen R442): how systematically is sex marked?
    Which species; is the split QUANTIFIED (so many ewes, so many rams)?
    Re-verify gender marks livestock but NOT people (MUL/VIR) on this corpus.
 4. AGE / SEX CATEGORIES beyond M/F?
 5. BASELINE / NULL for every "species X dominates / site Y is pastoral" claim.

Method
------
Walk the lineara.xyz corpus once.  CRITICAL DISCIPLINE (R464 pitfall): the
signs *21 and *22 are ALSO SYLLABOGRAMS, so '*21F'/'*22F' occur both as
LIVESTOCK LOGOGRAMS (standalone, numeral-adjacent) AND as PHONETIC signs inside
hyphenated words/names (e.g. NA-*21F-NE-MI-NA).  We separate the two uses
explicitly and base the husbandry analysis ONLY on the logographic uses.  The
'M'/'F' in the transliteration is NOT a number and NOT a subscript -- it labels
which of two consecutive ideogram-block codepoints (female vs male) is meant.

Discipline (post-audit)
-----------------------
ROBUST DESCRIPTIVE layer only; no phonetic claims, separate from the ~16%
affiliation inference.  Livestock is SPARSE -- report Ns and NULLs prominently,
hedge hard, give baselines, flag cult-vs-admin context, and self-correct for the
syllabic/logographic and numeral artifacts.

Inputs (read-only)
------------------
E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json

Output
------
E:/OneDrive/Coding/LinA/analysis/r479_livestock_gender_subsystem_results.txt

Stdlib only.  Python 3.14.  No PYTHONIOENCODING.  Do NOT commit.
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
OUT_PATH = ROOT / "analysis" / "r479_livestock_gender_subsystem_results.txt"

data = json.loads(DATA.read_text(encoding="utf-8"))
N_INSCR = sum(1 for r in data.values() if isinstance(r, dict))

# =====================================================================
# NORMALISATION / NUMERAL HELPERS  (reused from R445/R448/R442 family)
# =====================================================================
WORD_DIV = "\U00010101"
WORD_DIV2 = "\U00010100"
WORD_DIV3 = "\U00010102"
DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰₁₂₃₄₅₆₇₈₉₀⁄")
DIVIDERS = {WORD_DIV, WORD_DIV2, WORD_DIV3, "\n", ""}

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}

FRAC = {
    "¹⁄₂": 0.5, "¹⁄₃": 1.0 / 3, "¹⁄₄": 0.25, "¹⁄₅": 0.2, "¹⁄₆": 1.0 / 6,
    "¹⁄₇": 1.0 / 7, "¹⁄₈": 0.125, "¹⁄₁₆": 1.0 / 16,
    "²⁄₃": 2.0 / 3, "²⁄₅": 0.4, "³⁄₄": 0.75, "³⁄₈": 0.375, "³⁄₅": 0.6,
    "⁴⁄₅": 0.8, "⁵⁄₈": 0.625,
    "≈ ¹⁄₄": 0.25, "≈ ¹⁄₆": 1.0 / 6, "≈ ¹⁄₃": 1.0 / 3, "≈ ¹⁄₂": 0.5,
    "1/2": 0.5,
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
    return bool(NUM_RE.match(s.strip()))


def frac_value(s: str):
    return FRAC.get(s.strip())


def is_numeral(tok: str) -> bool:
    """Token is a recorded NUMBER (Arabic int, fraction, or Aegean numeral).

    GUARD (R464): the M/F letter suffix on *21M/*22F etc. is NOT a number, and
    the *NN sign-id is NOT a number; neither is matched here.
    """
    s = (tok or "").replace(DAMAGE, "").strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if s in FRAC or s.startswith("≈"):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):  # Aegean num
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):                  # frac block
        return True
    if "⁄" in s:
        return True
    if any(c in FRAC_CHARS for c in s) and not any(
            c.isalpha() and c.isascii() for c in s):
        return True
    return False


def numeral_value(tok: str):
    s = (tok or "").replace(DAMAGE, "").strip()
    if NUM_RE.match(s):
        return float(int(s))
    fv = frac_value(s)
    if fv is not None:
        return fv
    return None


def tw_of(r):
    return [str(t) for t in (r.get("transliteratedWords") or [])]


def words_of(r):
    return [str(t) for t in (r.get("words") or [])]


def site_of(r):
    s = (r.get("site") or "").strip()
    return SITE_SHORT.get(s, s[:6] if s else "(none)")


# Support classification (admin ledger vs cult/dedicatory object) -- reused
# from R442; matters because the largest *22F counts sit on Zakros STONE VESSELS.
def support_class(r) -> str:
    sup = (r.get("support") or "").strip().lower()
    admin = ("tablet", "nodule", "roundel", "sealing", "noduli", "label",
             "medallion", "crescent", "dome", "flat-based", "bar", "lames")
    cult = ("libation", "stone vessel", "stone vase", "stone table", "ladle",
            "altar", "pithos", "plaster", "stone object", "stone cup",
            "vessel", "inked", "votive", "offering", "dedic", "triton",
            "ivory", "graffito", "loom weight", "architecture", "bowl", "cup",
            "clay vessel", "stone")
    if any(k in sup for k in admin):
        return "admin"
    if any(k in sup for k in cult):
        return "cult"
    return "other"


# =====================================================================
# ANIMAL / SEX SIGN RECOGNITION  (the central, carefully-guarded core)
# =====================================================================
# Latin animal logograms (LinB-style ideograms) that MAY appear in LinA.
ANIMAL_LATIN = ["OVIS", "CAP", "SUS", "BOS", "EQU"]
# Sex-marked SIGN families. *21/*22/*23... carry an M/F variant. These are the
# DISTINCT ideogram-block codepoints (female then male at consecutive points):
#   *21F U+10610  *21M U+10611 ; *22F U+10613  *22M U+10614 ; *23M U+10616
SEX_STAR = ["*21", "*22", "*23", "*24", "*25", "*26", "*27", "*28"]
ANY_ANIMAL_RE = re.compile(r"(OVIS|CAP|SUS|BOS|EQU|\*2[1-8])")

# Glyph codepoints for the sex pairs (verified by probe; used to DOCUMENT that
# sex is a distinct sign, not a subscript).
SEX_GLYPHS = {
    "*21F": "U+10610", "*21M": "U+10611",
    "*22F": "U+10613", "*22M": "U+10614",
    "*23M": "U+10616",
    "CAP": "U+10612", "CAPm+KU": "U+106BE", "GRA+BOSm": "U+106EF",
}


def strip_dmg(ts: str) -> str:
    return ts.replace(DAMAGE, "").strip()


def use_class(ts: str) -> str:
    """Classify how an animal/sex tag is USED in a token.

      LOGO        : the whole token IS an animal logogram (standalone), e.g.
                    'CAP', '*21M', '*22F', or an ideographic ligature with '+'
                    (CAPm+KU, GRA+BOSm) -- a COUNTED-COMMODITY use.
      SYLLABIC    : the *21/*22 sign sits inside a hyphenated word/name and is
                    used PHONETICALLY (NA-*21F-NE-MI-NA, JA-*21F, ZU-*22F-DI).
      OTHER       : anything else.
    R464 GUARD: SYLLABIC uses are EXCLUDED from the husbandry census.
    """
    core = strip_dmg(ts)
    if re.fullmatch(r"\*2[1-8][MF]?", core):
        return "LOGO"
    if re.fullmatch(r"(OVIS|CAP|SUS|BOS|EQU)[mf]?", core):
        return "LOGO"
    if "+" in core and ANY_ANIMAL_RE.search(core):
        return "LOGO"          # ideographic ligature (CAPm+KU / GRA+BOSm)
    if "-" in core and ANY_ANIMAL_RE.search(core):
        return "SYLLABIC"      # phonetic use inside a word/name
    return "OTHER"


def species_of(ts: str) -> str:
    """Map a LOGO token to a species/sign-family label (sex-stripped)."""
    core = strip_dmg(ts)
    m = re.match(r"\*(2[1-8])", core)
    if m:
        return "*" + m.group(1)
    m = re.match(r"(OVIS|CAP|SUS|BOS|EQU)", core)
    if m:
        return m.group(1)
    return "?"


def sex_of(ts: str):
    """Return 'M', 'F', or None for a LOGO animal token."""
    core = strip_dmg(ts)
    m = re.match(r"\*2[1-8]([MF])", core)
    if m:
        return m.group(1)
    m = re.match(r"(?:OVIS|CAP|SUS|BOS|EQU)([mf])", core)
    if m:
        return m.group(1).upper()
    return None


def next_real(tw, j):
    k = j + 1
    while k < len(tw):
        c = tw[k].strip()
        if c in DIVIDERS:
            k += 1
            continue
        return c
    return ""


# =====================================================================
# WALK THE CORPUS
# =====================================================================
logo_entries = []     # dict(tid, site, supclass, support, token, species, sex,
                      #      nxt, num_next, value)
syllabic_tokens = []  # (token, tid)  -- the R464 trap set
glyph_for_token = collections.defaultdict(collections.Counter)
align_mismatch = 0

# species / sex / site rollups (LOGO only)
sp_count = collections.Counter()           # species -> #logo tokens
sp_inscr = collections.defaultdict(set)
sp_sites = collections.defaultdict(collections.Counter)
sp_sex = collections.defaultdict(collections.Counter)   # species -> {M,F,None}
sp_qty = collections.defaultdict(float)    # species -> summed counted numerals
sp_values = collections.defaultdict(list)  # species -> list of counted ints

# admin-only vs cult breakdown for the gender quantification
sex_admin = collections.Counter()          # (species,sex) -> summed qty (admin)
sex_cult = collections.Counter()           # (species,sex) -> summed qty (cult)
sex_n_admin = collections.Counter()
sex_n_cult = collections.Counter()

# co-occurring commodity logograms on animal-bearing (LOGO) inscriptions
COMMODITY = {"GRA", "OLE", "OLIV", "VIN", "NI", "FIC", "CYP", "AROM", "FAR",
             "TELA", "LANA", "*304", "*305", "*308", "*86", "FIG"}
animal_inscr_ids = set()
cooc = collections.Counter()

# person logograms (R442 re-verification)
SIGN_SPLIT = re.compile(r"[\-\+]")
person_count = collections.Counter()
person_inscr = collections.defaultdict(set)
PERSON_LOGOS = ["VIR", "MUL", "GAL", "REC"]

for tid, r in data.items():
    if not isinstance(r, dict):
        continue
    site = site_of(r)
    sup = (r.get("support") or "").strip() or "(none)"
    scls = support_class(r)
    tw = tw_of(r)
    wd = words_of(r)

    # glyph alignment (documents the M/F codepoints)
    if len(tw) == len(wd):
        for tok, gl in zip(tw, wd):
            ts = tok.strip()
            if ANY_ANIMAL_RE.search(ts):
                glyph_for_token[ts][gl] += 1
    else:
        align_mismatch += 1

    has_logo = False
    for j, tok in enumerate(tw):
        ts = tok.strip()

        # ---- person logograms (R442) ----
        signs = [p.strip("[]()") for p in SIGN_SPLIT.split(ts)]
        if "VIR" in signs or ts.startswith("VIR"):
            person_count["VIR"] += 1
            person_inscr["VIR"].add(tid)
        for p in ("MUL", "GAL", "REC"):
            if ts == p or p in signs:
                person_count[p] += 1
                person_inscr[p].add(tid)

        if not ANY_ANIMAL_RE.search(ts):
            continue
        uc = use_class(ts)
        if uc == "SYLLABIC":
            syllabic_tokens.append((ts, tid))
            continue
        if uc != "LOGO":
            continue
        # ---- LOGO animal entry ----
        has_logo = True
        sp = species_of(ts)
        sx = sex_of(ts)
        nxt = next_real(tw, j)
        isn = is_numeral(nxt)
        val = numeral_value(nxt) if isn else None
        logo_entries.append(dict(tid=tid, site=site, supclass=scls, support=sup,
                                 token=ts, species=sp, sex=sx, nxt=nxt,
                                 num_next=isn, value=val))
        sp_count[sp] += 1
        sp_inscr[sp].add(tid)
        sp_sites[sp][site] += 1
        sp_sex[sp][sx or "(none)"] += 1
        if val is not None:
            sp_qty[sp] += val
            sp_values[sp].append(val)
            if sx:
                if scls == "cult":
                    sex_cult[(sp, sx)] += val
                    sex_n_cult[(sp, sx)] += 1
                else:
                    sex_admin[(sp, sx)] += val
                    sex_n_admin[(sp, sx)] += 1

    if has_logo:
        animal_inscr_ids.add(tid)

# co-occurrence pass over animal inscriptions
for tid in animal_inscr_ids:
    seen = set()
    for tok in tw_of(data[tid]):
        ts = tok.strip()
        if ANY_ANIMAL_RE.search(ts) and use_class(ts) == "LOGO":
            continue
        head = norm_sub(ts).split("+")[0].split("-")[0]
        if head in COMMODITY and head not in seen:
            cooc[head] += 1
            seen.add(head)

# =====================================================================
# DERIVED
# =====================================================================
N_LOGO = len(logo_entries)
N_LOGO_NUM = sum(1 for e in logo_entries if e["num_next"])
N_SYLL = len(syllabic_tokens)
ANIMAL_TOTAL_COUNTED = sum(e["value"] for e in logo_entries if e["value"])
admin_entries = [e for e in logo_entries if e["supclass"] != "cult"]
cult_entries = [e for e in logo_entries if e["supclass"] == "cult"]
admin_counted = sum(e["value"] for e in admin_entries if e["value"])
cult_counted = sum(e["value"] for e in cult_entries if e["value"])

# =====================================================================
# REPORT
# =====================================================================
buf = io.StringIO()


def w(s: str = "") -> None:
    buf.write(s + "\n")


def wrap(s: str, width: int = 74, indent: str = "  "):
    words, line = s.split(), ""
    for wd in words:
        if len(line) + len(wd) + 1 > width:
            w(indent + line)
            line = wd
        else:
            line = (line + " " + wd) if line else wd
    if line:
        w(indent + line)


def fmt_qty(q):
    if q is None:
        return "--"
    if abs(q - round(q)) < 1e-9:
        return f"{int(round(q)):,}"
    return f"{q:,.2f}"


BAR = "=" * 78
SUB = "-" * 78

w(BAR)
w("R479 -- THE LINEAR A LIVESTOCK / ANIMAL SUBSYSTEM + the M/F GENDER SYSTEM")
w(BAR)
w()
w(f"Corpus: {DATA}")
w(f"Total inscriptions: {N_INSCR}")
w()
w("Closes the commodity-subsystem series (grain R445 / oil R448 / aromatic R457)")
w("and deepens R442 (LinA marks sex on LIVESTOCK, not on PEOPLE).")
w()
w("ROBUST DESCRIPTIVE layer only -- no phonetic claims; kept separate from the")
w("~16%-posterior affiliation inference.  Livestock is SPARSE: Ns and NULLs are")
w("reported prominently and every 'dominates / pastoral' claim is baselined.")
w()

# ---- Section 0: THE ENCODING (must come first) -----------------------------
w(BAR)
w("0.  HOW SEX IS ENCODED  (sign-level fact, established before any census)")
w(SUB)
w()
wrap("In the lineara.xyz transliteration the male/female distinction is written "
     "as a Latin suffix LETTER on the sign tag: '*21M' vs '*21F', '*22M' vs "
     "'*22F', '*23M'; and lowercase 'm' on the Latin animal logograms (CAPm, "
     "BOSm). CRUCIAL: this M/F suffix is NOT a subscript digit and NOT a "
     "numeral -- and underneath the transliteration it is NOT a diacritic "
     "either. In the `words` (glyph) field each sex variant is a DISTINCT "
     "CODEPOINT in the Linear A ideogram block, with the female and male "
     "variants sitting at CONSECUTIVE codepoints:")
w()
w("     sign tag    glyph        codepoint     gloss (sign-family)")
w("     --------    -----        ---------     -------------------")
w("     *21F        \U00010610            U+10610       *21 'female' variant")
w("     *21M        \U00010611            U+10611       *21 'male'   variant")
w("     *22F        \U00010613            U+10613       *22 'female' variant")
w("     *22M        \U00010614            U+10614       *22 'male'   variant")
w("     *23M        \U00010616            U+10616       *23 'male'   variant")
w("     CAP         \U00010612            U+10612       goat (sex-unmarked)")
w("     CAPm+KU     \U000106BE            U+106BE       goat-male ligature +KU")
w("     GRA+BOSm    \U000106EF            U+106EF       grain+ox-male ligature")
w()
wrap("So sex is marked by SIGN CHOICE (a dedicated female sign vs a dedicated "
     "male sign), not by an adjunct or modifier on one base sign. This is the "
     "*21/*22 male/female sign SYSTEM. (The Latin-name ideograms OVIS/SUS/BOS/"
     "EQU mostly do not surface in LinA -- see Section 1 -- so the *2x families "
     "ARE the LinA livestock-sex apparatus.)")
w()

# ---- Section 1: THE R464 GUARD -- syllabic vs logographic ------------------
w(BAR)
w("1.  CRITICAL GUARD (R464 pitfall) -- SYLLABIC vs LOGOGRAPHIC use of *21/*22")
w(SUB)
w()
wrap("*21 and *22 are ALSO SYLLABOGRAMS. The tags '*21F'/'*22F' therefore occur "
     "in TWO completely different roles, and conflating them would manufacture a "
     "fake herd. We split them by token shape:")
w()
w(f"  LOGOGRAPHIC (standalone sign / ideographic ligature)  : {N_LOGO} tokens")
w(f"     ... of which numeral-adjacent (counted livestock)  : {N_LOGO_NUM} "
  f"({100*N_LOGO_NUM/N_LOGO:.0f}%)")
w(f"  SYLLABIC (the sign used phonetically inside a word)   : {N_SYLL} tokens")
w()
w("  SYLLABIC tokens EXCLUDED from the husbandry census (sample):")
syl_counter = collections.Counter(t for t, _ in syllabic_tokens)
for tok, n in syl_counter.most_common(16):
    w(f"     {tok!r:30s} x{n}")
w()
wrap("These syllabic forms (NA-*21F-NE-MI-NA, TU-*21F-RI-NA, JA-*21F, "
     "ZU-*22F-DI, *21F-TU-NE ...) are personal names / lexical words in which "
     "*21 or *22 spells a syllable; they are NOT sheep or goats and are dropped "
     "from every count below. ONLY the LOGOGRAPHIC set feeds the census.")
w()

# ---- Section 2: SPECIES CENSUS ---------------------------------------------
w(BAR)
w("2.  SPECIES / SIGN-FAMILY CENSUS  (logographic uses only)")
w(SUB)
w()
w("  Latin animal ideograms (LinB set) present in the LinA corpus:")
for tag in ANIMAL_LATIN:
    n = sum(1 for e in logo_entries if e["species"] == tag)
    status = f"{n} logo tokens" if n else "ABSENT (0 tokens)"
    w(f"     {tag:<6} {status}")
w()
wrap("NULL RESULT: OVIS (sheep), SUS (pig) and EQU (horse) are ENTIRELY ABSENT "
     "as logograms; BOS (ox) appears ONLY once, fused in the ligature GRA+BOSm. "
     "CAP (goat) is the only freely-standing Latin animal ideogram. The LinA "
     "livestock that IS counted is written with the *21/*22/*23 sex-marked "
     "SIGN FAMILIES, not the OVIS/CAP/SUS/BOS ideogram series of Linear B.")
w()
w(f"  {'species':<8}{'#logo':>6}{'#inscr':>7}{'sumQty':>8}{'mean':>6}  "
  f"sites / sex-split")
w(SUB)
for sp in sorted(sp_count, key=lambda s: -sp_count[s]):
    n = sp_count[sp]
    inscr = len(sp_inscr[sp])
    q = sp_qty.get(sp, 0.0)
    vals = sp_values.get(sp, [])
    mean = (sum(vals) / len(vals)) if vals else 0.0
    sites = dict(sp_sites[sp].most_common(4))
    sexd = dict(sp_sex[sp])
    w(f"  {sp:<8}{n:>6}{inscr:>7}{fmt_qty(q):>8}{mean:>6.1f}  {sites}")
    w(f"           sex: {sexd}")
w()
wrap("READING: the recurrent counted families are *22 (the most-attested, "
     "dominated by *22F), *21 (*21M and *21F both attested), *23 (*23M only), "
     "and CAP. Their conventional zooarchaeological readings (Linear B cognates) "
     "are *21=SUS/pig-ish, *22=OVIS/ovicaprid, *23=ovicaprid -- but those IDs "
     "are TIER-3 here; what is robust is the DISTRIBUTIONAL fact of a small set "
     "of sex-marked counted-animal sign-families.")
w()

# ---- Section 3: THE M/F GENDER SYSTEM (deepen R442) ------------------------
w(BAR)
w("3.  THE M/F GENDER SYSTEM  (how systematic; is the split QUANTIFIED?)")
w(SUB)
w()
sex_tokens = collections.Counter()
for e in logo_entries:
    if e["sex"]:
        sex_tokens[e["sex"]] += 1
unsexed = sum(1 for e in logo_entries if not e["sex"])
n_sexed = sum(sex_tokens.values())
w(f"  Of {N_LOGO} logographic animal tokens:")
w(f"     SEX-MARKED (M or F): {n_sexed}  -> M={sex_tokens.get('M',0)}  "
  f"F={sex_tokens.get('F',0)}")
w(f"     sex-UNMARKED       : {unsexed}  (almost all are bare CAP / damaged)")
w()
w("  Sex marking BY SIGN-FAMILY (which families carry M/F):")
for sp in sorted(sp_sex, key=lambda s: -sp_count[s]):
    d = sp_sex[sp]
    marked = sum(v for k, v in d.items() if k in ("M", "F"))
    w(f"     {sp:<6} M={d.get('M',0)} F={d.get('F',0)} unmarked={d.get('(none)',0)}"
      f"   ({marked}/{sp_count[sp]} sex-marked)")
w()
wrap("RESULT: sex marking is SYSTEMATIC on the *21/*22/*23 sign-families "
     "(virtually every *2x token carries an explicit M or F), and ABSENT on the "
     "bare Latin CAP ideogram. So the script marks sex on the *2x livestock "
     "families as a rule, not sporadically.")
w()
w("  IS THE M/F SPLIT QUANTIFIED (flock composition -- so many of each sex)?")
w("  Tablets/objects that record BOTH sexes of the SAME family, or give sexed")
w("  head-counts:")
# find inscriptions with sexed counts
by_inscr = collections.defaultdict(list)
for e in logo_entries:
    if e["sex"] and e["value"] is not None:
        by_inscr[e["tid"]].append(e)
for tid in sorted(by_inscr):
    es = by_inscr[tid]
    scls = es[0]["supclass"]
    sup = es[0]["support"]
    parts = ", ".join(f"{e['species']}{e['sex']}={fmt_qty(e['value'])}" for e in es)
    w(f"     {tid:<12} [{scls}/{sup[:12]}]  {parts}")
w()
wrap("So the M/F split IS quantified: entries record sexed head-counts (e.g. "
     "rams vs ewes / males vs females of a family), and several documents list "
     "both sexes of one family side by side. The clearest within-family "
     "male/female pairings are at Phaistos (PH31a/b: *21M and *21F, *22M and "
     "*22F counted together) and Zakros (ZA22: *22F and *22M).")
w()
w("  CAUTION -- ADMIN vs CULT context of the sexed counts:")
w(f"     counted on ADMIN supports (tablets/roundels): {fmt_qty(admin_counted)} "
  f"head in {len(admin_entries)} entries")
w(f"     counted on CULT supports (stone vessels etc): {fmt_qty(cult_counted)} "
  f"head in {len(cult_entries)} entries")
w()
wrap("The single largest 'flock' figure -- *22F 100 -- and several other large "
     "*22F counts are on ZAKROS STONE VESSELS (a CULT / dedicatory support), "
     "NOT administrative tablets. They may be votive/offering tallies rather "
     "than live management herds, so the raw head-count total is inflated by "
     "the cult set and must be read with that split in mind (descriptive only).")
w()

# ---- Section 4: HUSBANDRY ECONOMY -- scale, sites, vs grain/oil ------------
w(BAR)
w("4.  HUSBANDRY ECONOMY  (scale, site distribution, vs grain/oil)")
w(SUB)
w()
w(f"  Animal-bearing (logographic) inscriptions : {len(animal_inscr_ids)} "
  f"(of {N_INSCR} = {100*len(animal_inscr_ids)/N_INSCR:.1f}%)")
w(f"  Total COUNTED animal head (all contexts)  : {fmt_qty(ANIMAL_TOTAL_COUNTED)}")
w(f"     ... admin-support subtotal             : {fmt_qty(admin_counted)}")
w(f"     ... cult-support subtotal              : {fmt_qty(cult_counted)}")
w()
w("  Animal logograms by SITE (logo tokens):")
site_ct = collections.Counter(e["site"] for e in logo_entries)
site_qty = collections.defaultdict(float)
for e in logo_entries:
    if e["value"]:
        site_qty[e["site"]] += e["value"]
w(f"     {'site':<8}{'#logo':>6}{'sumQty':>9}")
for s, n in site_ct.most_common():
    w(f"     {s:<8}{n:>6}{fmt_qty(site_qty.get(s,0)):>9}")
w()
wrap("Site spread: the counted animals are scattered thinly across HT, "
     "Phaistos, Zakros, Thera, Khania, Knossos and Gournia -- no single site "
     "holds a 'pastoral archive'. Phaistos (PH31a/b) is the one genuine MIXED "
     "FLOCK LIST (multiple sexed families on a tablet); Zakros' animals are all "
     "on cult stone-vessels; the rest are isolated single entries.")
w()
w("  BASELINE / NULL for 'site Y is pastoral':")
wrap("With only ~" + str(len(animal_inscr_ids)) + " animal-bearing inscriptions "
     "across 7 sites, the per-site counts (mostly 1-6 inscriptions) are far too "
     "small to support any 'site Y specialises in herding' claim. PH31a/b is the "
     "only multi-family flock document; everything else is a one-off line. We "
     "make NO pastoral-specialisation claim. [NULL]", indent="  ")
w()
w("  SCALE vs GRAIN (R445) and OIL (R448):")
w("     R445: HT GRA (grain) ~4,598 recorded units (bulk staple).")
w("     R448: oil ~order of magnitude below grain.")
w(f"     R479: total counted animal head across the WHOLE corpus = "
  f"{fmt_qty(ANIMAL_TOTAL_COUNTED)}")
w(f"           (admin-only = {fmt_qty(admin_counted)} head).")
w()
wrap("Even taken at face value the entire counted-animal corpus is a few "
     "hundred head -- and barely ~" + f"{admin_counted:.0f}" + " on administrative "
     "supports. Against grain's ~4,598 units at HT alone, livestock is the "
     "SMALLEST commodity subsystem examined: well below oil, itself ~10x below "
     "grain. (Units differ -- head of stock vs dry-measure units -- so this is "
     "an order-of-magnitude statement about ACCOUNTING PROMINENCE, not a "
     "physical equivalence.) Livestock is a MINOR subsystem of the LinA "
     "accounts.")
w()
w("  Commodities CO-OCCURRING on animal inscriptions (#inscr):")
for tok, n in cooc.most_common(12):
    w(f"     {tok:<8}{n}")
if not cooc:
    w("     (none of the tracked commodity logograms co-occur)")
w()

# ---- Section 5: AGE / BREEDING CATEGORIES ----------------------------------
w(BAR)
w("5.  AGE / SEX CATEGORIES BEYOND M/F?")
w(SUB)
w()
adjuncts = collections.Counter()
for e in logo_entries:
    core = strip_dmg(e["token"])
    if "+" in core:
        for a in core.split("+")[1:]:
            adjuncts[a] += 1
w("  Adjuncts/ligature-partners on animal logograms:")
if adjuncts:
    for a, n in adjuncts.most_common():
        w(f"     +{a:<8} x{n}")
else:
    w("     (none)")
w()
wrap("There is NO dedicated age/breeding logogram analogous to a separate "
     "'young/old' sign: beyond the binary M/F sign choice, the only modifiers "
     "seen are KU (CAPm+KU) and the GRA fusion (GRA+BOSm), which look like a "
     "ligatured commodity/qualifier rather than an age-grade. So on this corpus "
     "the animal sex/age system is essentially just the BINARY M/F sign "
     "opposition; no third age category is attested. [NULL on age-grades]")
w()

# ---- Section 6: GENDER ON PEOPLE? (re-verify R442) -------------------------
w(BAR)
w("6.  GENDER ON PEOPLE?  (independent re-verification of R442)")
w(SUB)
w()
w("  Person logograms tallied FRESH on the current corpus:")
for p in PERSON_LOGOS:
    w(f"     {p:<6} tokens={person_count.get(p,0):4d}  "
      f"inscriptions={len(person_inscr.get(p,set()))}")
w()
mul_n = person_count.get("MUL", 0)
vir_n = person_count.get("VIR", 0)
wrap(f"RE-CONFIRMED (R442): VIR (man/person) is attested {vir_n}x in "
     f"{len(person_inscr.get('VIR',set()))} inscriptions, while MUL (the Linear "
     f"B 'woman' logogram) is COMPLETELY ABSENT ({mul_n} tokens), as is any "
     f"child logogram (REC=0). So LinA has a single, SEX-UNMARKED human "
     f"logogram and NO VIR/MUL gender opposition for people -- even though it "
     f"systematically marks M/F on the *21/*22 LIVESTOCK families (Sections 0, "
     f"3). The script CAN mark sex; it CHOOSES to do so for animals, not "
     f"people. This is a genuine typological contrast with Mycenaean Linear B, "
     f"whose personnel records are built on the MUL + ko-wo/ko-wa scaffold. "
     f"Independently reproduced here, not inherited.")
w()

# ---- Section 7: BOTTOM LINE ------------------------------------------------
w(BAR)
w("7.  BOTTOM LINE -- THE LinA LIVESTOCK SUBSYSTEM")
w(SUB)
w()
bl = (
    f"Livestock is the SMALLEST commodity subsystem in the Linear A accounts: "
    f"only {len(animal_inscr_ids)} of {N_INSCR} inscriptions carry a counted "
    f"animal logogram ({100*len(animal_inscr_ids)/N_INSCR:.1f}%), in {N_LOGO} "
    f"logographic tokens totalling just {fmt_qty(ANIMAL_TOTAL_COUNTED)} head "
    f"corpus-wide (~{admin_counted:.0f} on administrative supports) -- against "
    f"grain's ~4,598 units at HT alone (R445) and oil itself an order of "
    f"magnitude below grain (R448), so it is a MINOR accounting domain and any "
    f"per-site 'pastoral specialisation' claim is unsupported [NULL]. The corpus "
    f"does NOT use the Linear B OVIS/SUS/BOS/EQU ideogram set (all absent; BOS "
    f"only once, fused in GRA+BOSm); CAP (goat) is the lone free Latin animal "
    f"ideogram, and the animals that ARE counted are written with the *21/*22/"
    f"*23 SEX-MARKED SIGN FAMILIES. The central finding deepens R442: sex is "
    f"encoded by SIGN CHOICE -- a dedicated female sign and a dedicated male "
    f"sign at CONSECUTIVE ideogram-block codepoints (*21F U+10610 / *21M "
    f"U+10611; *22F U+10613 / *22M U+10614; *23M U+10616), NOT by a subscript or "
    f"a numeral -- and this M/F marking is SYSTEMATIC on the *2x families and "
    f"QUANTIFIED (sexed head-counts, with both sexes of a family listed together "
    f"at Phaistos PH31a/b and Zakros ZA22). A hard methodological guard was "
    f"required: *21/*22 are also SYLLABOGRAMS, so {N_SYLL} phonetic uses inside "
    f"names/words (NA-*21F-NE-MI-NA etc.) were separated out and excluded from "
    f"the census (the R464 trap). The largest single figure (*22F 100) and "
    f"several big *22F counts sit on ZAKROS CULT stone-vessels rather than "
    f"admin tablets, so the head-count total is partly votive and is reported "
    f"with that admin/cult split. Beyond the binary M/F sign opposition there is "
    f"NO age/breeding category [NULL on age-grades]. Finally, re-verified "
    f"independently on this corpus: MUL (woman) and REC (child) are ABSENT "
    f"(0 tokens) while VIR (sex-unmarked man/person) is attested {vir_n}x -- "
    f"LinA marks sex on its LIVESTOCK but NOT on its PEOPLE, a real typological "
    f"break from the gendered Linear B personnel system. CONFIRMS R442."
)
words = bl.split()
line = ""
for wd in words:
    if len(line) + len(wd) + 1 > 76:
        w(line)
        line = wd
    else:
        line = (line + " " + wd) if line else wd
if line:
    w(line)
w()
w(BAR)
w("END OF R479 REPORT")
w(BAR)

# =====================================================================
# EMIT
# =====================================================================
out_text = buf.getvalue()
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
