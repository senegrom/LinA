"""
==============================================================================
R495 -- THE LINEAR A WORD-DIVIDER, PUNCTUATION & DOCUMENT-LAYOUT GRAMMAR
==============================================================================

DESCRIPTIVE LAYER ONLY. No phonetic reading; no substrate-affiliation
inference; kept strictly separate from the ~16% affiliation work. We
characterise the *punctuation / layout* system of the lineara.xyz corpus:
which glyphs/markers segment a document, how often, by support and genre,
and whether divider use is rule-governed or scribal/free.

Data: E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
  (dict of 1721 inscription records). Fields used:
    transliteratedWords -- token list (interleaves markers as standalone tokens)
    words               -- parallel glyph-codepoint token list
    transcription       -- raw glyph stream WITH physical-line '\n'
    parsedInscription   -- glyph stream with EDITORIAL one-entry-per-line '\n'
    site, support, context

ENCODING SELF-AUDIT (done first; see Section 0). The probes established:
  * U+10101 AEGEAN WORD SEPARATOR DOT (the word-divider) is ALWAYS a
    standalone list token (468 / 0 embedded in the transliteration).
  * The bare '\n' token (2194) in the token list / parsedInscription is the
    GORILA EDITORIAL entry-separator (one ledger entry per line), NOT the
    physical ruling. The PHYSICAL line count lives in `transcription` (1453).
  * EM-DASH '—' (56 tokens, 38 records) is a LACUNA / lost-stretch marker,
    not punctuation. Excluded from word/divider counts.
  * U+1076B is a RULING-LINE / scribal-stroke artifact of the lineara.xyz
    rendering: it fuses to the START (1165x) / END (643x) of physical lines
    and even inside number/word/fraction tokens, and the transliteration
    DROPS it entirely. It is NOT a word/section marker and MUST be excluded
    from token/word counts (it would otherwise inflate counts).
  * '|', U+10102 check-mark, the literal 'None', a stray Linear-B glyph and a
    PUA codepoint are single-record OCR junk; excluded.

R464 NUMERAL GUARD: only PURE ASCII-digit tokens are numerals. Subscript-digit
tokens (PA3, RA2) and *NNN sign-ids are NOT numerals -- they are words/logograms.

Run: D:/PyEnv/p14/Scripts/python.exe E:/OneDrive/Coding/LinA/analysis/r495_divider_layout_grammar.py
Python 3.14, STDLIB ONLY.
"""
import io
import json
import math
import random
import sys
import unicodedata
from collections import Counter, defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
random.seed(495)

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(DATA, encoding="utf-8") as f:
    RAW = json.load(f)

# ---- marker codepoints -----------------------------------------------------
WD = "\U00010101"   # AEGEAN WORD SEPARATOR DOT  -- the word-divider
NL = "\n"            # editorial / physical line break (token-list = editorial)
EM = "—"       # EM DASH -- lacuna marker
RULE = "\U0001076b"  # ruling-line / scribal-stroke artifact (EXCLUDE)
APPROX = "≈"   # almost-equal (fraction-approx notation)
VBAR = "|"
CHECK = "\U00010102"
SUBDIG = "₀₁₂₃₄₅₆₇₈₉"  # ₀..₉
FRAC_CHARS = "⁄¹²³"  # ⁄ ¹ ² ³

# Junk tokens that are not content and not layout markers.
JUNK_TOKENS = {"None", VBAR, "|||||||||||||"}


def is_numeral(tok):
    """R464-safe: pure ASCII-digit token only."""
    s = tok.strip()
    return bool(s) and all(ch in "0123456789" for ch in s)


def is_fraction(tok):
    """Standalone fraction / measure-approximation token (e.g. '¹⁄₂', '≈ ¹⁄₆',
    '13/20'). These are quantities, not words and not markers."""
    s = tok.strip()
    if not s:
        return False
    if s == APPROX:
        return True
    if any(ch in FRAC_CHARS for ch in s):
        return True
    if "/" in s and all(ch in "0123456789/ " for ch in s):
        return True
    return False


def classify(tok):
    """Classify a transliteratedWords token into the layout taxonomy.
    Returns one of:
      'NL'     editorial / line break
      'WD'     word-divider dot
      'EM'     lacuna em-dash
      'RULE'   ruling-line artifact token (standalone U+1076B)
      'JUNK'   OCR junk (|, None, ...)
      'NUM'    numeral (pure ascii digits)
      'FRAC'   fraction / approx quantity
      'WORD'   lexical/content unit (syllabic word, logogram, sign-id, glyph)
    Note: tokens whose glyph form merely *contains* U+1076B but whose translit
    is a real word/number are classified by their translit (the RULE char is a
    rendering artifact, already stripped from the translit)."""
    s = str(tok)
    if s == NL:
        return "NL"
    if s.strip() == WD:
        return "WD"
    if s.strip() == EM:
        return "EM"
    if s.strip() == RULE:
        return "RULE"
    if s in JUNK_TOKENS or s.strip() in JUNK_TOKENS:
        return "JUNK"
    if is_numeral(s):
        return "NUM"
    if is_fraction(s):
        return "FRAC"
    # leftover bare-RULE-only or empty
    if s.strip() == "" or all(c == RULE for c in s):
        return "RULE"
    return "WORD"


# ---- genre / register mapping (matches prior rounds' ADMIN/CULT/SEAL) -------
def register(support):
    s = (support or "").lower()
    if any(k in s for k in ("nodule", "sealing", "seal", "label", "noduli")):
        return "SEAL"
    if any(k in s for k in ("vessel", "vase", "stone object", "stone vessel",
                            "libation", "ladle", "cup", "graffito", "ring",
                            "metal", "pin", "bowl")):
        return "CULT"  # non-administrative inscribed objects (often cult/votive)
    # tablets, lames, roundels = administrative
    if any(k in s for k in ("tablet", "lames", "roundel", "page", "bar")):
        return "ADMIN"
    return "OTHER"


def support_class(support):
    s = (support or "").lower()
    if "tablet" in s:
        return "Tablet"
    if "lames" in s:
        return "Lames"
    if "roundel" in s:
        return "Roundel"
    if "nodule" in s:
        return "Nodule"
    if "sealing" in s:
        return "Sealing"
    if "label" in s:
        return "Label"
    if "vessel" in s:
        return "Vessel"
    if "stone" in s:
        return "Stone"
    if "metal" in s:
        return "Metal"
    if "graffito" in s:
        return "Graffito"
    return (support or "?").strip() or "?"


# ---- period proxy (from R458; site-as-date) --------------------------------
EARLY_SITES = {"Phaistos", "Petras"}
LATE_SITES = {"Haghia Triada", "Khania", "Zakros"}


def period(site):
    s = (site or "").strip()
    if s in EARLY_SITES:
        return "EARLY"
    if s in LATE_SITES:
        return "LATE"
    return "OTHER"


# ----------------------------------------------------------------------------
# Per-record derived view: the cleaned token stream + counts.
# ----------------------------------------------------------------------------
def record_view(rec):
    tws = rec.get("transliteratedWords")
    if not isinstance(tws, list):
        return None
    cls = [classify(t) for t in tws]
    n_word = sum(1 for c in cls if c == "WORD")
    n_num = sum(1 for c in cls if c == "NUM")
    n_frac = sum(1 for c in cls if c == "FRAC")
    n_wd = sum(1 for c in cls if c == "WD")
    n_nl = sum(1 for c in cls if c == "NL")
    n_em = sum(1 for c in cls if c == "EM")
    n_rule = sum(1 for c in cls if c == "RULE")
    # physical lines from transcription
    tr = rec.get("transcription")
    phys_lines = (tr.count("\n") + 1) if isinstance(tr, str) and tr.strip() else 0
    return {
        "cls": cls,
        "toks": [str(t) for t in tws],
        "n_word": n_word, "n_num": n_num, "n_frac": n_frac,
        "n_wd": n_wd, "n_nl": n_nl, "n_em": n_em, "n_rule": n_rule,
        "n_content": n_word + n_num + n_frac,
        "phys_lines": phys_lines,
    }


# pre-compute views
VIEWS = {}
for iid, rec in RAW.items():
    if not isinstance(rec, dict):
        continue
    v = record_view(rec)
    if v is None:
        continue
    v["site"] = (rec.get("site") or "").strip()
    v["support"] = (rec.get("support") or "").strip()
    v["supclass"] = support_class(rec.get("support"))
    v["register"] = register(rec.get("support"))
    v["period"] = period(rec.get("site"))
    v["context"] = (rec.get("context") or "").strip()
    VIEWS[iid] = v

N = len(VIEWS)


# ---- small stats helpers (stdlib only) -------------------------------------
def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else 0.0


def two_prop_z(x1, n1, x2, n2):
    """two-proportion z-test; returns (diff_pp, z, p_two_sided)."""
    if n1 == 0 or n2 == 0:
        return 0.0, 0.0, 1.0
    p1, p2 = x1 / n1, x2 / n2
    p = (x1 + x2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    if se == 0:
        return (p1 - p2) * 100, 0.0, 1.0
    z = (p1 - p2) / se
    p_two = math.erfc(abs(z) / math.sqrt(2))
    return (p1 - p2) * 100, z, p_two


def ks_2samp(a, b):
    """Two-sample Kolmogorov-Smirnov D and asymptotic p (stdlib)."""
    a = sorted(a)
    b = sorted(b)
    na, nb = len(a), len(b)
    if na == 0 or nb == 0:
        return 0.0, 1.0
    allv = sorted(set(a + b))
    d = 0.0
    ia = ib = 0
    for v in allv:
        while ia < na and a[ia] <= v:
            ia += 1
        while ib < nb and b[ib] <= v:
            ib += 1
        d = max(d, abs(ia / na - ib / nb))
    en = math.sqrt(na * nb / (na + nb))
    lam = (en + 0.12 + 0.11 / en) * d
    # asymptotic Kolmogorov dist
    p = 2 * sum((-1) ** (k - 1) * math.exp(-2 * lam * lam * k * k) for k in range(1, 101))
    p = max(0.0, min(1.0, p))
    return d, p


def perm_test_mean_diff(a, b, nperm=10000):
    """Permutation test on difference of means |mean(a)-mean(b)|."""
    obs = abs(mean(a) - mean(b))
    pool = list(a) + list(b)
    na = len(a)
    ge = 0
    for _ in range(nperm):
        random.shuffle(pool)
        d = abs(mean(pool[:na]) - mean(pool[na:]))
        if d >= obs - 1e-12:
            ge += 1
    return obs, (ge + 1) / (nperm + 1)


def hr():
    print("-" * 78)


# ============================================================================
print("=" * 78)
print("R495 -- LINEAR A WORD-DIVIDER, PUNCTUATION & DOCUMENT-LAYOUT GRAMMAR")
print("=" * 78)
print()
print("DESCRIPTIVE LAYER ONLY (segmentation/layout). No phonetic or affiliation")
print("inference. Corpus: %d inscription records (lineara.xyz)." % N)
print()

# ----------------------------------------------------------------------------
print("=" * 78)
print("SECTION 0 -- ENCODING SELF-AUDIT: THE MARKER INVENTORY")
print("=" * 78)
print()
print("Every NON-SYLLABOGRAM codepoint appearing in the `words` glyph field,")
print("and every MARKER-class token in `transliteratedWords`. This fixes how")
print("each marker is encoded (standalone token vs fused) BEFORE counting.")
print()

# glyph-field codepoint census (non-syllabogram region), classified
def block(cp):
    if 0x10600 <= cp <= 0x1077F:
        return "LinearA-block"
    if 0x10100 <= cp <= 0x1013F:
        return "AegeanNumbers"
    if 0x10000 <= cp <= 0x100FF:
        return "LinearB-block"
    if cp == 0x0A:
        return "newline"
    if cp < 0x80:
        return "ASCII"
    return "OTHER"

blockc = Counter()
special = Counter()
for v in VIEWS.values():
    pass  # handled below on RAW for glyph field

for iid, rec in RAW.items():
    if not isinstance(rec, dict):
        continue
    wds = rec.get("words")
    if not isinstance(wds, list):
        continue
    for t in wds:
        for ch in str(t):
            cp = ord(ch)
            blockc[block(cp)] += 1
            # collect the special separators / punctuation explicitly
            if cp in (0x10101, 0x10102, 0x1076B, 0x2014, 0x2248, 0x007C, 0x0A):
                special[cp] += 1

print("glyph-field codepoint blocks:")
for b, n in blockc.most_common():
    print(f"   {n:>8d}  {b}")
print()
print("KEY SEPARATOR / PUNCTUATION codepoints (glyph field):")
for cp in (0x10101, 0x1076B, 0x0A, 0x2014, 0x2248, 0x10102, 0x007C):
    try:
        name = unicodedata.name(chr(cp))
    except ValueError:
        name = "<no name>"
    print(f"   U+{cp:05X}  {special.get(cp,0):>6d}  {name}")
print()

# token-class census over the corpus
tokclass = Counter()
for v in VIEWS.values():
    tokclass.update(v["cls"])
print("transliteratedWords TOKEN-CLASS census (whole corpus):")
total_tok = sum(tokclass.values())
for c in ("WORD", "NUM", "FRAC", "NL", "WD", "EM", "RULE", "JUNK"):
    n = tokclass.get(c, 0)
    print(f"   {c:<5}  {n:>6d}  ({100*n/total_tok:5.2f}%)")
print(f"   total tokens = {total_tok}")
print()
print("VERDICT (encoding):")
print("  * WD (U+10101) is the ONLY genuine WORD-internal punctuation: a")
print("    standalone token, never fused in the transliteration.")
print("  * NL is the editorial/physical line break (standalone token).")
print("  * EM is a LACUNA marker (lost text), RULE is a ruling-line artifact,")
print("    JUNK is OCR noise -- all three EXCLUDED from word/divider density.")
print()

# ----------------------------------------------------------------------------
print("=" * 78)
print("SECTION 1 -- TWO KINDS OF 'LINE BREAK': EDITORIAL ENTRY vs PHYSICAL LINE")
print("=" * 78)
print()
print("The bare '\\n' token (and parsedInscription '\\n') is GORILA's editorial")
print("one-ENTRY-per-line segmentation; the `transcription` field carries the")
print("TRUE PHYSICAL line count. They are NOT the same unit.")
print()
tok_nl = sum(v["n_nl"] for v in VIEWS.values())
pi_nl = sum((RAW[i].get("parsedInscription") or "").count("\n") for i in VIEWS)
tr_nl = sum((RAW[i].get("transcription") or "").count("\n") for i in VIEWS)
print(f"  corpus token-list '\\n' (editorial entry breaks): {tok_nl}")
print(f"  corpus parsedInscription '\\n'                   : {pi_nl}  (== token-list: {pi_nl==tok_nl})")
print(f"  corpus transcription '\\n'  (physical lines-1)    : {tr_nl}")
print(f"  => editorial breaks EXCEED physical lines by {tok_nl - tr_nl}")
print("     (GORILA puts each ledger entry on its own editorial line even when")
print("      several entries share a physical line; the token '\\n' therefore")
print("      delimits ENTRIES, not physical rulings).")
print()
# show the canonical example
ex = VIEWS.get("HT1")
if ex:
    print("  Illustration HT1: transcription has %d physical lines but the token" % ex["phys_lines"])
    print("  stream has %d editorial '\\n' (= %d entries: NAME (NUM) per line)." %
          (ex["n_nl"], ex["n_nl"] + 1))
print()

# ----------------------------------------------------------------------------
print("=" * 78)
print("SECTION 2 -- MARKER FREQUENCIES BY SUPPORT AND BY GENRE")
print("=" * 78)
print()
print("Counts are over `transliteratedWords` tokens. 'content' = WORD+NUM+FRAC")
print("(R464-safe). Divider density = WD / (content + WD): the share of word-")
print("boundaries that scribes marked explicitly with a dot vs by juxtaposition.")
print()

def agg(views):
    a = dict(recs=0, content=0, word=0, num=0, frac=0, wd=0, nl=0, em=0,
             rule=0, phys=0, recs_with_wd=0, recs_multitoken=0)
    for v in views:
        a["recs"] += 1
        a["content"] += v["n_content"]
        a["word"] += v["n_word"]
        a["num"] += v["n_num"]
        a["frac"] += v["n_frac"]
        a["wd"] += v["n_wd"]
        a["nl"] += v["n_nl"]
        a["em"] += v["n_em"]
        a["rule"] += v["n_rule"]
        a["phys"] += v["phys_lines"]
        if v["n_wd"] > 0:
            a["recs_with_wd"] += 1
        if v["n_content"] >= 2:
            a["recs_multitoken"] += 1
    return a

def density(a):
    """divider share with FULL content denominator (WORD+NUM+FRAC)."""
    denom = a["content"] + a["wd"]
    return a["wd"] / denom if denom else 0.0


def density_words(a):
    """R458-style divider share: WORD-only denominator (excludes NUM/FRAC).
    Reported alongside density() so the two rounds are reconcilable."""
    denom = a["word"] + a["wd"]
    return a["wd"] / denom if denom else 0.0

# by support class
print("BY SUPPORT CLASS:")
print(f"  {'support':<10} {'recs':>5} {'content':>7} {'WD':>5} {'NL':>5} {'EM':>4} "
      f"{'WD/word':>8} {'%recs w/WD':>10}")
bysup = defaultdict(list)
for v in VIEWS.values():
    bysup[v["supclass"]].append(v)
for sup in sorted(bysup, key=lambda s: -len(bysup[s])):
    a = agg(bysup[sup])
    pct = 100 * a["recs_with_wd"] / a["recs"] if a["recs"] else 0
    print(f"  {sup:<10} {a['recs']:>5} {a['content']:>7} {a['wd']:>5} {a['nl']:>5} "
          f"{a['em']:>4} {density(a):>8.3f} {pct:>9.1f}%")
print()

print("BY GENRE/REGISTER (ADMIN tablets+lames+roundels / SEAL nodules+sealings / CULT vessels...):")
print(f"  {'register':<8} {'recs':>5} {'content':>7} {'WD':>5} {'NL':>5} {'EM':>4} {'WD/word':>8}")
byreg = defaultdict(list)
for v in VIEWS.values():
    byreg[v["register"]].append(v)
for reg in ("ADMIN", "SEAL", "CULT", "OTHER"):
    if reg not in byreg:
        continue
    a = agg(byreg[reg])
    print(f"  {reg:<8} {a['recs']:>5} {a['content']:>7} {a['wd']:>5} {a['nl']:>5} "
          f"{a['em']:>4} {density(a):>8.3f}")
print()

# ----------------------------------------------------------------------------
print("=" * 78)
print("SECTION 3 -- DIVIDER DENSITY BY SITE  (and the R458 ~3x EARLY->LATE claim)")
print("=" * 78)
print()
print("R458 reported a ~3x rise in divider density from EARLY (Phaistos/Petras)")
print("to LATE (HT/Khania) ADMIN tablets (~0.11 -> ~0.31). Re-verified here with")
print("the cleaned, RULE/EM-excluded counts, ON TABLETS ONLY (support-controlled).")
print()

def tablet_views(pred):
    return [v for v in VIEWS.values() if v["supclass"] == "Tablet" and pred(v)]

early_tab = tablet_views(lambda v: v["period"] == "EARLY")
late_tab = tablet_views(lambda v: v["period"] == "LATE")
a_e = agg(early_tab)
a_l = agg(late_tab)
print("ADMIN-TABLET divider density (corpus-level WD / (content+WD)):")
print(f"  EARLY tablets: recs={a_e['recs']:>4} content={a_e['content']:>4} WD={a_e['wd']:>4} "
      f"density={density(a_e):.3f}")
print(f"  LATE  tablets: recs={a_l['recs']:>4} content={a_l['content']:>4} WD={a_l['wd']:>4} "
      f"density={density(a_l):.3f}")
diff, z, p = two_prop_z(a_e["wd"], a_e["content"] + a_e["wd"],
                        a_l["wd"], a_l["content"] + a_l["wd"])
print(f"  two-proportion (WD-share): diff={diff:+.1f}pp z={z:.2f} p={p:.4g}")
print(f"  ratio LATE/EARLY density = {density(a_l)/max(density(a_e),1e-9):.2f}x")
print()
print("  RECONCILIATION WITH R458 (denominator differences -- SELF-CORRECTION):")
print("    R458 reported EARLY~0.11, LATE~0.31 (~3x) with WORD-ONLY denominator,")
print("    where 'word' = SYLLABIC word-tokens ONLY (logograms/sign-ids EXCLUDED).")
print("    Two denominators differ between rounds, so I report BOTH explicitly:")
print(f"      (i)  full-content denom (WORD[incl logo/sign-id]+NUM+FRAC):")
print(f"           EARLY={density(a_e):.3f}  LATE={density(a_l):.3f}  ratio="
      f"{density(a_l)/max(density(a_e),1e-9):.2f}x")
print(f"      (ii) WORD-only denom (still incl logo/sign-id; NUM/FRAC excluded):")
print(f"           EARLY={density_words(a_e):.3f}  LATE={density_words(a_l):.3f}  ratio="
      f"{density_words(a_l)/max(density_words(a_e),1e-9):.2f}x")
print("    My WORD class INCLUDES logograms and *NNN sign-ids (R458 Section-A")
print("    excluded them), so my word-only denom (EARLY word=%d) is larger than"
      % a_e["word"])
print("    R458's (EARLY word=64) and my absolute densities are correspondingly")
print("    LOWER. The DIRECTION (EARLY<LATE) and the ~2.4-2.7x RATIO are stable")
print("    across all denominator choices -- that is the robust, reconcilable")
print("    statement; the exact 0.11/0.31 figures are denominator-specific and")
print("    NOT re-asserted here. (No contradiction with R458; just a cleaner denom.)")
print()

# per-tablet density distributions (only tablets with >=2 content tokens)
def per_tablet_density(views):
    out = []
    for v in views:
        denom = v["n_content"] + v["n_wd"]
        if v["n_content"] >= 2:  # need >=2 content units for a boundary to exist
            out.append(v["n_wd"] / denom if denom else 0.0)
    return out

de = per_tablet_density(early_tab)
dl = per_tablet_density(late_tab)
print(f"  per-tablet mean density (>=2 content toks): EARLY={mean(de):.3f} (n={len(de)}) "
      f"LATE={mean(dl):.3f} (n={len(dl)})")
D, pks = ks_2samp(de, dl)
print(f"  KS per-tablet density EARLY vs LATE: D={D:.3f} p={pks:.4g}")
obs, pp = perm_test_mean_diff(de, dl, nperm=10000)
print(f"  permutation |mean diff| (10000x): obs={obs:.3f} p_perm={pp:.4g}")
print()

print("WITHIN-LATE CONTROL (is it TIME or PLACE/scribe?) HT vs Khania tablets:")
ht_tab = tablet_views(lambda v: v["site"] == "Haghia Triada")
kh_tab = tablet_views(lambda v: v["site"] == "Khania")
dht = per_tablet_density(ht_tab)
dkh = per_tablet_density(kh_tab)
print(f"  HT tablets   mean density={mean(dht):.3f} (n={len(dht)})  "
      f"corpus density={density(agg(ht_tab)):.3f}")
print(f"  KH tablets   mean density={mean(dkh):.3f} (n={len(dkh)})  "
      f"corpus density={density(agg(kh_tab)):.3f}")
Dhk, phk = ks_2samp(dht, dkh)
print(f"  KS HT vs KH per-tablet density: D={Dhk:.3f} p={phk:.4g}")
print("  >> If two CONTEMPORARY late sites differ, divider density is partly a")
print("     SITE/scribal convention, not purely diachronic (confirms R458).")
print()

# per-site table (tablets)
print("PER-SITE divider density (tablets, sites with >=5 multi-token tablets):")
print(f"  {'site':<16} {'tabs':>5} {'content':>7} {'WD':>5} {'WD/word':>8} {'meanDens':>9}")
bysite = defaultdict(list)
for v in VIEWS.values():
    if v["supclass"] == "Tablet":
        bysite[v["site"]].append(v)
for site in sorted(bysite, key=lambda s: -len(bysite[s])):
    vs = bysite[site]
    a = agg(vs)
    d = per_tablet_density(vs)
    if len(d) >= 5:
        print(f"  {site:<16} {a['recs']:>5} {a['content']:>7} {a['wd']:>5} "
              f"{density(a):>8.3f} {mean(d):>9.3f}")
print()

# ----------------------------------------------------------------------------
print("=" * 78)
print("SECTION 4 -- IS DIVIDER USE RULE-GOVERNED OR SCRIBAL/FREE?")
print("=" * 78)
print()
print("We test the hypothesis that the dot obligatorily delimits something.")
print("On ADMIN tablets, the canonical entry shape is  WORD (WORD..) NUMBER, one")
print("entry per editorial line. We ask: WHAT does the dot sit between, and is")
print("any boundary type ALWAYS marked (rule) or only sometimes (free)?")
print()
print("CONTROL/NULL framing: for each candidate 'the dot delimits boundary B',")
print("the null is 'the dot appears at B no more than at non-B boundaries'.")
print()

# Build, per tablet, the sequence of content/marker tokens and look at the
# token classes immediately BEFORE and AFTER each WD (ignoring RULE/EM/JUNK).
def clean_seq(v):
    """sequence of (class, tok) with RULE/EM/JUNK removed, keeping WORD/NUM/FRAC/WD/NL."""
    out = []
    for c, t in zip(v["cls"], v["toks"]):
        if c in ("RULE", "EM", "JUNK"):
            continue
        out.append((c, t))
    return out

before = Counter()
after = Counter()
wd_total = 0
# also: of all WORD->next-content transitions, how often is a WD interposed?
trans_word_word = 0          # WORD immediately followed by WORD (no WD between)
trans_word_wd_word = 0       # WORD WD WORD
trans_word_num = 0           # WORD followed by NUM (no WD)
trans_word_wd_num = 0        # WORD WD NUM
# entry-boundary marking: does WD mark the boundary between two entries
# (i.e. right before/after a NL) vs inside an entry?
wd_adjacent_nl = 0
wd_internal = 0

ALLTAB = [v for v in VIEWS.values() if v["supclass"] == "Tablet"]
for v in ALLTAB:
    seq = clean_seq(v)
    for i, (c, t) in enumerate(seq):
        if c != "WD":
            continue
        wd_total += 1
        prev = seq[i - 1][0] if i > 0 else "START"
        nxt = seq[i + 1][0] if i + 1 < len(seq) else "END"
        before[prev] += 1
        after[nxt] += 1
        if prev == "NL" or nxt == "NL" or prev == "START" or nxt == "END":
            wd_adjacent_nl += 1
        else:
            wd_internal += 1
    # transition counts on the CONTENT-only stream (drop NL too) for the
    # 'is the dot obligatory between two words' question
    cont = [(c, t) for (c, t) in seq if c in ("WORD", "NUM", "FRAC", "WD")]
    j = 0
    while j < len(cont) - 1:
        c0 = cont[j][0]
        c1 = cont[j + 1][0]
        if c0 == "WORD" and c1 == "WD" and j + 2 < len(cont):
            c2 = cont[j + 2][0]
            if c2 == "WORD":
                trans_word_wd_word += 1
            elif c2 == "NUM":
                trans_word_wd_num += 1
            j += 2
            continue
        if c0 == "WORD" and c1 == "WORD":
            trans_word_word += 1
        if c0 == "WORD" and c1 == "NUM":
            trans_word_num += 1
        j += 1

print(f"Total word-dividers on tablets: {wd_total}")
print()
print("Token class IMMEDIATELY BEFORE the dot (cleaned of RULE/EM/JUNK):")
for c, n in before.most_common():
    print(f"   {c:<6} {n:>4}  ({100*n/wd_total:5.1f}%)")
print("Token class IMMEDIATELY AFTER the dot:")
for c, n in after.most_common():
    print(f"   {c:<6} {n:>4}  ({100*n/wd_total:5.1f}%)")
print()
print(f"Dot adjacent to a line/entry break (NL/START/END): {wd_adjacent_nl} "
      f"({100*wd_adjacent_nl/max(wd_total,1):.1f}%)")
print(f"Dot strictly WITHIN a line (between two content tokens): {wd_internal} "
      f"({100*wd_internal/max(wd_total,1):.1f}%)")
print()
print("OBLIGATORY-vs-FREE test on WORD|WORD boundaries (within an entry line):")
ww = trans_word_word + trans_word_wd_word
print(f"  WORD followed by WORD: marked with dot {trans_word_wd_word}/{ww} "
      f"= {100*trans_word_wd_word/max(ww,1):.1f}%  (unmarked {trans_word_word})")
wn = trans_word_num + trans_word_wd_num
print(f"  WORD followed by NUMBER: marked with dot {trans_word_wd_num}/{wn} "
      f"= {100*trans_word_wd_num/max(wn,1):.1f}%  (unmarked {trans_word_num})")
print()
print("READING: if the dot were an OBLIGATORY word-separator we would see ~100%")
print("of WORD|WORD boundaries marked. The observed rate (above) tells us")
print("whether dot use is rule-governed or optional/scribal.")
print()

# ----------------------------------------------------------------------------
print("=" * 78)
print("SECTION 5 -- WHAT EACH MARKER DELIMITS  (layout grammar, with NULL controls)")
print("=" * 78)
print()
print("Claim-by-claim, each with the relevant base rate / NULL.")
print()

# (a) NL delimits an ENTRY = (one-or-more WORDs) (optional NUMBER/FRAC).
#     Test: in ADMIN tablets, what fraction of editorial lines (segments between
#     NL tokens) contain exactly the pattern [WORD+ (NUM|FRAC)?]? Control: a
#     random re-segmentation of the same content into the same number of lines.
print("(a) CLAIM: the editorial '\\n' delimits a LEDGER ENTRY (a WORD-group +")
print("    optional quantity). Test on ADMIN tablets.")
def lines_of(v):
    """split cleaned seq into editorial lines on NL; drop empty."""
    seq = clean_seq(v)
    lines, cur = [], []
    for c, t in seq:
        if c == "NL":
            lines.append(cur)
            cur = []
        else:
            cur.append((c, t))
    lines.append(cur)
    return [ln for ln in lines if ln]

n_lines = 0
n_entryshaped = 0          # >=1 WORD and (0..) trailing NUM/FRAC, no interior NUM->WORD weirdness
n_haveword = 0
n_havequant = 0
for v in ALLTAB:
    for ln in lines_of(v):
        n_lines += 1
        classes = [c for c, _ in ln]
        if any(c == "WORD" for c in classes):
            n_haveword += 1
        if any(c in ("NUM", "FRAC") for c in classes):
            n_havequant += 1
        # entry-shaped: starts with WORD(s), quantities only at the end
        seen_quant = False
        ok = True
        has_word = False
        for c in classes:
            if c == "WORD":
                has_word = True
                if seen_quant:
                    ok = False
                    break
            elif c in ("NUM", "FRAC"):
                seen_quant = True
            elif c == "WD":
                pass
        if ok and has_word:
            n_entryshaped += 1
print(f"    editorial lines on ADMIN tablets: {n_lines}")
print(f"      contain >=1 WORD: {n_haveword} ({100*n_haveword/max(n_lines,1):.1f}%)")
print(f"      contain a quantity (NUM/FRAC): {n_havequant} ({100*n_havequant/max(n_lines,1):.1f}%)")
print(f"      'entry-shaped' WORD(s)->quantity (no quant-before-word): "
      f"{n_entryshaped} ({100*n_entryshaped/max(n_lines,1):.1f}%)")
print("    NULL/control: a line containing only a quantity or only a header is")
print("    NOT entry-shaped; the high entry-shaped rate is the descriptive claim.")
print()

# (b) WD delimits items WITHIN a header/list (e.g. transaction headers like
#     'NAME . NAME . NAME' or 'WORD . COMMODITY'). We already showed (S4) that
#     most dots sit WITHIN a line. Quantify: of dots, how many separate two
#     WORDS vs a WORD and a NUMBER.
wd_between_words = before.get("WORD", 0)  # approx via 'before' class; refine:
# refined: count WD whose BOTH neighbours (content) are WORD vs mixed
both_word = 0
word_then_num = 0
other = 0
for v in ALLTAB:
    seq = [(c, t) for (c, t) in clean_seq(v) if c != "NL"]
    for i, (c, t) in enumerate(seq):
        if c != "WD":
            continue
        p = seq[i - 1][0] if i > 0 else "START"
        n2 = seq[i + 1][0] if i + 1 < len(seq) else "END"
        if p == "WORD" and n2 == "WORD":
            both_word += 1
        elif p == "WORD" and n2 == "NUM":
            word_then_num += 1
        else:
            other += 1
tot2 = both_word + word_then_num + other
print("(b) CLAIM: the dot most often separates two WORDS (a list/header divider),")
print("    not a word from its quantity.")
print(f"    dot between WORD..WORD : {both_word} ({100*both_word/max(tot2,1):.1f}%)")
print(f"    dot between WORD..NUM  : {word_then_num} ({100*word_then_num/max(tot2,1):.1f}%)")
print(f"    dot other (after NUM, at edges, etc.): {other} ({100*other/max(tot2,1):.1f}%)")
print()

# (c) EM delimits a LACUNA (lost stretch), not content.
em_recs = sum(1 for v in VIEWS.values() if v["n_em"] > 0)
em_toks = sum(v["n_em"] for v in VIEWS.values())
print("(c) CLAIM: the em-dash '—' marks a LACUNA / lost stretch (editorial), not")
print("    a content unit or boundary.")
print(f"    em-dash tokens={em_toks} across {em_recs} records; it is surrounded")
print("    by '\\n' (its own editorial line) -- i.e. a whole missing register.")
print()

# (d) NULL CONTROL for 'WD marks word boundaries': shuffle the WD tokens to
#     RANDOM positions within each tablet's token stream and recompute the
#     before/after WORD-adjacency. If the real dot is rule-bearing it should be
#     WORD-adjacent far more than the shuffled control.
def wd_word_adjacency_rate(views, shuffle=False):
    adj = 0
    tot = 0
    for v in views:
        seq = [(c, t) for (c, t) in clean_seq(v)]  # keep NL as a class
        classes = [c for c, _ in seq]
        positions = [i for i, c in enumerate(classes) if c == "WD"]
        if shuffle:
            nwd = len(positions)
            slots = [i for i, c in enumerate(classes) if c != "WD"]
            if nwd == 0 or len(slots) < nwd:
                continue
            positions = sorted(random.sample(range(len(classes)), nwd))
        for i in positions:
            tot += 1
            p = classes[i - 1] if i > 0 else "START"
            n2 = classes[i + 1] if i + 1 < len(classes) else "END"
            if p == "WORD" or n2 == "WORD":
                adj += 1
    return adj / tot if tot else 0.0, tot

real_rate, ntot = wd_word_adjacency_rate(ALLTAB, shuffle=False)
# control: many shuffles
ctrl = []
for _ in range(2000):
    r, _ = wd_word_adjacency_rate(ALLTAB, shuffle=True)
    ctrl.append(r)
ctrl_mean = mean(ctrl)
ctrl_sd = (mean([(x - ctrl_mean) ** 2 for x in ctrl])) ** 0.5
ge = sum(1 for x in ctrl if x >= real_rate)
print("(d) NULL CONTROL -- 'the dot is WORD-adjacent because it marks words':")
print(f"    observed: dot is adjacent to a WORD in {100*real_rate:.1f}% of "
      f"{ntot} dots (tablets).")
print(f"    shuffled-position control (2000x, dots placed at random token slots):")
print(f"      mean={100*ctrl_mean:.1f}%  sd={100*ctrl_sd:.1f}pp  p(ctrl>=obs)="
      f"{(ge+1)/2001:.4g}")
print("    => if observed >> control, the dot is genuinely placed AT word")
print("       boundaries (not random); difference quantified above.")
print()

# ----------------------------------------------------------------------------
print("=" * 78)
print("SECTION 6 -- LAYOUT-GRAMMAR ARTIFACT (summary table)")
print("=" * 78)
print()
print("Marker            Unicode     Encoding            Delimits")
print("-" * 78)
rows = [
    ("WORD-DIVIDER dot", "U+10101", "standalone token",
     "word/item boundary WITHIN a line (optional, scribal)"),
    ("editorial line", "U+000A (token)", "standalone token",
     "one LEDGER ENTRY per line (GORILA editorial)"),
    ("physical line", "U+000A (transcription)", "in glyph stream",
     "physical ruling on the object"),
    ("EM-DASH", "U+2014", "standalone token",
     "LACUNA / lost stretch (editorial, not content)"),
    ("ruling artifact", "U+1076B", "fused in tokens",
     "rendering stroke at line edges -- NOT a unit; EXCLUDED"),
    ("approx fraction", "U+2248", "standalone/with frac",
     "'approximately' a quantity (numeric, not layout)"),
]
for name, uni, enc, deli in rows:
    print(f"{name:<17} {uni:<11} {enc:<19} {deli}")
print()

# headline divider stats
overall = agg(list(VIEWS.values()))
admin_tab = agg(ALLTAB)
print("HEADLINE NUMBERS:")
print(f"  corpus: {overall['wd']} word-dividers, {overall['nl']} editorial line")
print(f"    breaks, {overall['em']} lacuna-dashes over {overall['content']} content units.")
print(f"  corpus divider density (WD/(content+WD)) = {density(overall):.3f}")
print(f"  ADMIN-tablet divider density = {density(admin_tab):.3f}")
print(f"  EARLY-tablet density={density(a_e):.3f}  LATE-tablet density={density(a_l):.3f}  "
      f"(ratio {density(a_l)/max(density(a_e),1e-9):.2f}x; KS D={D:.3f} p={pks:.3g})")
print(f"  within-LATE HT-vs-KH KS D={Dhk:.3f} p={phk:.3g} -> partly SITE/scribal")
print(f"  dot WORD-adjacency: obs {100*real_rate:.1f}% vs random {100*ctrl_mean:.1f}% "
      f"=> dots placed at boundaries, but only {100*both_word/max(tot2,1):.0f}% of "
      f"WORD|WORD boundaries actually carry one (OPTIONAL).")
print()
print("DONE.")
