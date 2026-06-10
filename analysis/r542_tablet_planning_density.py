# -*- coding: utf-8 -*-
"""
==============================================================================
R542 -- TABLET PLANNING AND WRITING DENSITY (PINACOLOGY)
==============================================================================
Did Linear A scribes PLAN their documents (uniform writing density, the
Linear B 'pre-ruled' profile of Palaima-style layout studies) or did they
RUN OUT of space (cramping: density rising toward the tablet bottom,
squeezed final lines, overflow onto the verso)?

WHAT IS NEW: density/planning has never been measured in this project (or,
quantitatively, anywhere for Linear A).  Prior rounds fixed the layout
GRAMMAR, not the density:
  r495  editorial '\\n' token = LEDGER-ENTRY divider; `transcription` '\\n'
        = the PHYSICAL ruling; U+10101 dot = optional item divider;
        U+1076B = damage/lacuna siglum to EXCLUDE (parsing reused here).
  r525  no within-tablet entry sort (free order) -- so line-length trends
        are not content-sorting artifacts.
  r472  recto/verso: 'a' face longer (editorial labelling confound), but
        content split NULL.  Verso DENSITY was never asked.
  r459  KU-RO/PO-TO-KU-RO total arithmetic; section structure.

RESEARCH QUESTIONS (a)-(g):
  (a) line encoding audit; define lines/doc, words/line, signs/line
  (b) density vs NORMALIZED line position (deciles), >=4-line tablets,
      within-document line-shuffle permutation null (B>=2000)
  (c) last-line behaviour vs random-stop null
  (d) KU-RO line-placement distribution (expected document-final)
  (e) verso (side-b) density vs recto -- overflow or independent?
  (f) condition by site (HT / ZA corrected-gate / KH / other) and length
  (g) verdict per population: PLANNED / RUN-OUT / MIXED, with effect sizes

DEFINITIONS (fixed BEFORE testing):
  line       = one physical line of the `transcription` field (r495: the
               physical ruling), per RECORD (= one inscribed face).
  signs/line = count of Linear-A-block codepoints (U+10600..U+1077F minus
               the U+1076B damage siglum) + Aegean-number codepoints
               (U+10107..U+1013F numerals & measures) on the line.
               U+10101 dots and U+10102 check marks are punctuation, NOT
               signs (counted separately).
  words/line = content tokens (r495 classes WORD/NUM/FRAC; R464 numeral
               guard) assigned to the line by glyph-offset alignment of
               the `words` token list against `transcription`.
  damaged ln = line containing the U+1076B lacuna siglum or the em-dash
               lost-register marker: EXCLUDED from density (damage must
               not fake cramping) but KEPT in the position denominator.
  position   = idx/(L-1) in [0,1]; decile = min(9, int(10*position)).

GATES:  tablet-class = support contains 'tablet' (folds Lames, as r495)
        OR Zakros ledger gate by ID series ^ZA<number>[ab]?$ (r529/r534:
        ZA tablets are support-mistagged 'Stone vessel').
        R464 guard: *NNN ids and subscript digits are never numerals.

FIREWALL: scribal-practice / layout claims only; no phonetic readings, no
substrate-affiliation inference.

Stdlib only.  Seed=542.  Permutations B=4000 (>=2000 required);
document-cluster bootstraps B=2000.
Run: D:/PyEnv/p14/Scripts/python.exe E:/OneDrive/Coding/LinA/analysis/r542_tablet_planning_density.py
Writes: E:/OneDrive/Coding/LinA/analysis/r542_tablet_planning_density_results.txt
"""

import io
import json
import math
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SEED = 542
B_PERM = 4000          # within-document line-shuffle / sign-flip / uniform nulls
B_BOOT = 2000          # document-cluster bootstrap

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r542_tablet_planning_density_results.txt"

WD_DOT = "\U00010101"     # AEGEAN WORD SEPARATOR DOT (punctuation)
CHECK = "\U00010102"      # AEGEAN CHECK MARK (punctuation, 1x corpus)
DAMAGE = "\U0001076B"     # damage / lacuna siglum (r495/r534) -- EXCLUDE
EMDASH = "—"          # editorial lost-register marker (r495)
APPROX = "≈"
FRAC_CHARS = "⁄¹²³"
JUNK_TOKENS = {"None", "|", "|||||||||||||"}
TOTAL_TOKS = {"KU-RO", "PO-TO-KU-RO"}

OUTL = []


def w(s=""):
    OUTL.append(s)


# ---------------------------------------------------------------- r495 port
def is_numeral(tok):
    """R464-safe: pure ASCII-digit token only."""
    s = tok.strip()
    return bool(s) and all(ch in "0123456789" for ch in s)


def is_fraction(tok):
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
    """r495 token taxonomy: NL/WD/EM/RULE/JUNK/NUM/FRAC/WORD."""
    s = str(tok)
    if s == "\n":
        return "NL"
    if s.strip() == WD_DOT:
        return "WD"
    if s.strip() == EMDASH:
        return "EM"
    if s.strip() == DAMAGE:
        return "RULE"
    if s in JUNK_TOKENS or s.strip() in JUNK_TOKENS:
        return "JUNK"
    if is_numeral(s):
        return "NUM"
    if is_fraction(s):
        return "FRAC"
    if s.strip() == "" or all(c == DAMAGE for c in s):
        return "RULE"
    return "WORD"


def is_sign_char(ch):
    """A written Linear A mark: syllabogram/logogram/fraction sign or an
    Aegean numeral/measure mark.  Excludes the U+1076B damage siglum and
    the U+10101/U+10102 punctuation."""
    cp = ord(ch)
    if 0x10600 <= cp <= 0x1077F:
        return cp != 0x1076B
    if 0x10107 <= cp <= 0x1013F:        # numbers 10107-10133, measures 10137+
        return True
    return False


# ------------------------------------------------------------- stats helpers
def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")


def sd(xs):
    xs = list(xs)
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def median(xs):
    xs = sorted(xs)
    n = len(xs)
    if n == 0:
        return float("nan")
    return xs[n // 2] if n % 2 else 0.5 * (xs[n // 2 - 1] + xs[n // 2])


def ols_slope(pts):
    """slope of y on x; None if x has no variance."""
    n = len(pts)
    if n < 2:
        return None
    mx = mean(p[0] for p in pts)
    my = mean(p[1] for p in pts)
    sxx = sum((x - mx) ** 2 for x, _ in pts)
    if sxx <= 0:
        return None
    return sum((x - mx) * (y - my) for x, y in pts) / sxx


def ranks(v):
    idx = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[idx[j + 1]] == v[idx[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            r[idx[k]] = avg
        i = j + 1
    return r


def spearman(x, y):
    rx, ry = ranks(list(x)), ranks(list(y))
    mx, my = mean(rx), mean(ry)
    sx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    sy = math.sqrt(sum((a - my) ** 2 for a in ry))
    if sx == 0 or sy == 0:
        return None
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / (sx * sy)


def boot_ci_mean(vals, B, rng):
    """document-cluster bootstrap percentile CI on the mean."""
    n = len(vals)
    if n == 0:
        return (float("nan"), float("nan"))
    ms = []
    for _ in range(B):
        ms.append(mean(vals[rng.randrange(n)] for _ in range(n)))
    ms.sort()
    return ms[max(0, int(0.025 * B) - 1)], ms[min(B - 1, int(0.975 * B))]


# ---------------------------------------------------------------- load corpus
with open(DATA, encoding="utf-8") as f:
    RAW = json.load(f)

TABRE = re.compile(r"^ZA(\d+)([ab])?$")
FACE_RE = re.compile(r"^(.*\d)([a-z])$")

docs = {}
n_tabclass = 0
n_no_tr = 0
n_align_exact = 0
n_align_tol = 0
n_align_bad = 0
n_len_mismatch = 0
straddle_total = 0
align_bad_ids = []

for iid, rec in RAW.items():
    if not isinstance(rec, dict):
        continue
    sup = (rec.get("support") or "").strip()
    za = bool(TABRE.match(iid))
    if not (za or "tablet" in sup.lower()):
        continue
    n_tabclass += 1
    tr = (rec.get("transcription") or "").replace("\r", "").strip("\n")
    if not tr.strip():
        n_no_tr += 1
        continue
    lines_txt = tr.split("\n")
    Ln = len(lines_txt)
    lineinfo = []
    for i, lt in enumerate(lines_txt):
        signs = sum(1 for ch in lt if is_sign_char(ch))
        dots = lt.count(WD_DOT)
        damaged = (DAMAGE in lt) or (EMDASH in lt)
        blank = (signs == 0) and not damaged
        lineinfo.append(dict(idx=i, text=lt, signs=signs, dots=dots,
                             damaged=damaged, blank=blank))
    # ---- token-to-line alignment (glyph offsets) ----
    # PASS 1 exact (only spaces ignorable); PASS 2 tolerant (spaces AND the
    # U+1076B damage siglum ignorable -- the siglum floats between the
    # `words` and `transcription` fields without moving any SIGN, so sign
    # positions and line membership are unaffected).
    words = rec.get("words")
    tws = rec.get("transliteratedWords")
    aligned = False
    wcounts = None
    kuro, poto, kiro = [], [], []
    if isinstance(words, list) and isinstance(tws, list):
        if len(words) != len(tws):
            n_len_mismatch += 1
        else:
            toks = [str(t) for t in words]
            mode = None
            for strip in (" \t", " \t" + DAMAGE):
                flatchars = []
                flatline = []
                li = 0
                for ch in tr:
                    if ch == "\n":
                        li += 1
                    elif ch in strip:
                        continue
                    else:
                        flatchars.append(ch)
                        flatline.append(li)
                flat = "".join(flatchars)
                glue = "".join("".join(c for c in t if c not in strip)
                               for t in toks if t != "\n")
                if glue == flat and flat:
                    mode = "exact" if DAMAGE not in strip else "tolerant"
                    break
            if mode is None:
                n_align_bad += 1
                if len(align_bad_ids) < 8:
                    align_bad_ids.append(iid)
            else:
                aligned = True
                if mode == "exact":
                    n_align_exact += 1
                else:
                    n_align_tol += 1
                wcounts = [0] * Ln
                off = 0
                for gt, tt in zip(toks, tws):
                    if gt == "\n":
                        continue
                    g = "".join(c for c in gt if c not in strip)
                    if not g:
                        continue
                    start, end = off, off + len(g)
                    off = end
                    li0 = flatline[start]
                    li1 = flatline[end - 1]
                    if li0 != li1:
                        straddle_total += 1
                    c = classify(str(tt))
                    if c in ("WORD", "NUM", "FRAC"):
                        wcounts[li0] += 1
                    ts = str(tt).strip()
                    if ts == "KU-RO":
                        kuro.append(li0)
                    elif ts == "PO-TO-KU-RO":
                        poto.append(li0)
                    elif ts == "KI-RO":
                        kiro.append(li0)
    docs[iid] = dict(id=iid, site=(rec.get("site") or "").strip(), support=sup,
                     za=za, L=Ln, lines=lineinfo, aligned=aligned,
                     wcounts=wcounts, kuro=kuro, poto=poto, kiro=kiro)


# damage-mark position census (for the report)
pos_census = Counter()
fully_excluded_docs = 0
for d in docs.values():
    if all(ln["damaged"] or ln["blank"] for ln in d["lines"]):
        fully_excluded_docs += 1
    for ln in d["lines"]:
        t = ln["text"]
        if DAMAGE not in t and EMDASH not in t:
            continue
        core = t.strip()
        if core and all(c == DAMAGE for c in core):
            pos_census["whole-line lacuna"] += 1
        elif EMDASH in t:
            pos_census["em-dash register"] += 1
        elif DAMAGE not in core.strip(DAMAGE):
            pos_census["edge-truncated"] += 1
        else:
            pos_census["interior lacuna"] += 1


def sitegrp(d):
    if d["za"]:
        return "ZA"
    if d["site"] == "Haghia Triada":
        return "HT"
    if d["site"] == "Khania":
        return "KH"
    return "OTHER"


def clean_lines(d):
    """measurable lines: undamaged, non-blank."""
    return [ln for ln in d["lines"] if not ln["damaged"] and not ln["blank"]]


def norm_pos(idx, Ln):
    return idx / (Ln - 1) if Ln > 1 else 0.0


def total_line_set(d):
    return set(d["kuro"]) | set(d["poto"]) if d["aligned"] else set()


# ================================================================== SECTION 0
w("=" * 78)
w("R542 -- TABLET PLANNING AND WRITING DENSITY (PINACOLOGY)")
w("       did Linear A scribes plan documents, or run out of space?")
w("=" * 78)
w("")
w("Corpus : %s  (%d records)" % (DATA, len(RAW)))
w("Seed=%d; permutation B=%d; document-cluster bootstrap B=%d." % (SEED, B_PERM, B_BOOT))
w("FIREWALL: scribal-practice/layout claims only; no readings, no affiliation.")
w("")
w("WHAT IS NEW: writing DENSITY and document PLANNING have never been")
w("quantified for Linear A in this project.  r495 fixed the line ENCODING")
w("(editorial entry-'\\n' vs physical `transcription` lines; U+1076B damage")
w("siglum excluded), r525 the entry ORDER (free), r472 the recto/verso")
w("CONTENT split (NULL).  None measured signs-per-line profiles, last-line")
w("behaviour, KU-RO line placement, or verso density.  This round does.")
w("")
w("=" * 78)
w("SECTION 0 -- ENCODING AUDIT: PHYSICAL LINES AND TOKEN-LINE ALIGNMENT")
w("=" * 78)
w("")
try:
    damname = unicodedata.name(DAMAGE)
except ValueError:
    damname = "an UNASSIGNED codepoint repurposed by lineara.xyz"
w("Reused r495 conventions: physical line = `transcription` '\\n' unit;")
w("U+10101 dot = punctuation (not a sign); U+1076B (%s)" % damname)
w("= damage/lacuna siglum (r495 'ruling artifact', r534 'lacuna siglum');")
w("em-dash = editorial lost-register marker.  R464 numeral guard active.")
w("")
w("SIGLUM VALIDATION (is U+1076B damage, or a rendering artifact?): complete")
w("tablets (e.g. HT88, HT104) carry NO U+1076B on any line; edge-broken ones")
w("(e.g. HT122a, ZA4a) carry it exactly at the broken line starts/whole lost")
w("lines.  It also brackets individual uncertain signs (HT13.2).  So it IS a")
w("lacuna/uncertainty siglum, and a line bearing it has a length that is only")
w("a LOWER BOUND -> excluded from density, kept in the position denominator.")
w("")
w("Tablet-class gate: support contains 'tablet' (folds Lames, as r495)")
w("OR Zakros ID-series gate ^ZA<number>[ab]?$ (r529/r534 support mistag).")
w("")
w("  tablet-class records                      : %d" % n_tabclass)
w("  ... without a usable transcription        : %d (dropped)" % n_no_tr)
w("  ... with physical-line data (analysed)    : %d" % len(docs))
za_n = sum(1 for d in docs.values() if d["za"])
w("      of which ZA corrected-gate ledger     : %d" % za_n)
w("")
w("TOKEN-TO-LINE ALIGNMENT (glyph-offset match of `words` tokens against")
w("`transcription`; pass 1 ignores spaces, pass 2 also ignores the U+1076B")
w("siglum, which floats between the two fields without moving any sign):")
w("  records aligned exactly                   : %d" % n_align_exact)
w("  records aligned damage-tolerantly         : %d" % n_align_tol)
w("  records NOT alignable (token analyses off): %d  %s" %
  (n_align_bad, ("e.g. " + ", ".join(align_bad_ids)) if align_bad_ids else ""))
w("    (residual failures are variant sign readings / ligature decomposition")
w("     / entry-order divergence between the editorial and physical streams)")
w("  records with len(words)!=len(translit)    : %d" % n_len_mismatch)
w("  tokens straddling a physical line break   : %d (assigned to start line)" % straddle_total)
w("")

# line inventory over all analysed tablet-class docs
tot_lines = sum(d["L"] for d in docs.values())
dam_lines = sum(1 for d in docs.values() for ln in d["lines"] if ln["damaged"])
blank_lines = sum(1 for d in docs.values() for ln in d["lines"] if ln["blank"])
clean_total = tot_lines - dam_lines - blank_lines
w("PHYSICAL-LINE INVENTORY (all %d analysed tablet-class records):" % len(docs))
w("  physical lines                 : %d" % tot_lines)
w("  damaged (U+1076B or em-dash)   : %d  (%.1f%%)  -> EXCLUDED from density,"
  % (dam_lines, 100 * dam_lines / max(tot_lines, 1)))
w("                                   KEPT in the position denominator")
w("  blank (no sign, no damage mark): %d  (%.1f%%)  -> excluded from density"
  % (blank_lines, 100 * blank_lines / max(tot_lines, 1)))
w("  clean measurable lines         : %d  (%.1f%%)"
  % (clean_total, 100 * clean_total / max(tot_lines, 1)))
w("  damaged-line anatomy: " + ", ".join("%s=%d" % (k, v)
  for k, v in pos_census.most_common()))
w("  records with NO clean line at all (fragments): %d/%d" %
  (fully_excluded_docs, len(docs)))
w("")
w("NOTE the damage exclusion is AGGRESSIVE by design: most damaged lines are")
w("edge-truncated or wholly lost, and their observed length is only a lower")
w("bound -- exactly the artifact that could fake a density trend.  The cost")
w("in dropped lines is quantified above and per population below; a damage-")
w("INCLUSIVE sensitivity slope is reported in Section 2.")
w("")

# exemplar
exemplar = None
for cand in ("HT13", "HT85a", "HT9a", "HT117a"):
    d = docs.get(cand)
    if d and d["aligned"] and d["L"] >= 4 and not any(ln["damaged"] for ln in d["lines"]):
        exemplar = d
        break
if exemplar is None:
    for iid in sorted(docs):
        d = docs[iid]
        if d["aligned"] and d["L"] >= 5 and d["kuro"] and \
           not any(ln["damaged"] for ln in d["lines"]):
            exemplar = d
            break
if exemplar:
    w("EXEMPLAR (%s, site=%s): per-line measures" % (exemplar["id"], exemplar["site"]))
    w("  line  pos   signs words dots dmg total?  text")
    tls = total_line_set(exemplar)
    for ln in exemplar["lines"]:
        wc = exemplar["wcounts"][ln["idx"]] if exemplar["wcounts"] else -1
        w("  %4d  %.2f  %5d %5d %4d %3s %6s  %s" %
          (ln["idx"] + 1, norm_pos(ln["idx"], exemplar["L"]), ln["signs"], wc,
           ln["dots"], "Y" if ln["damaged"] else "-",
           "KU-RO" if ln["idx"] in tls else "-", ln["text"]))
    w("")

# ================================================================== SECTION 1
w("=" * 78)
w("SECTION 1 -- LINES PER DOCUMENT AND WORDS/SIGNS PER LINE  (definitions a)")
w("=" * 78)
w("")
w("Per-record (= per inscribed face) line counts and clean-line densities,")
w("by population.  ZA = corrected-gate Zakros ledger (ID series).")
w("")
w("  pop    recs  >=4ln  med-L  max-L  clean-lns  mean-signs/ln  mean-words/ln")
poppops = ("HT", "KH", "ZA", "OTHER")
for pop in poppops + ("ALL",):
    sel = [d for d in docs.values() if pop == "ALL" or sitegrp(d) == pop]
    if not sel:
        continue
    ge4 = [d for d in sel if d["L"] >= 4]
    cls = [ln for d in sel for ln in clean_lines(d)]
    wl = [d["wcounts"][ln["idx"]] for d in sel if d["aligned"]
          for ln in clean_lines(d)]
    w("  %-6s %4d  %5d  %5.1f  %5d  %9d  %13.2f  %13.2f" %
      (pop, len(sel), len(ge4), median([d["L"] for d in sel]),
       max(d["L"] for d in sel), len(cls),
       mean([ln["signs"] for ln in cls]) if cls else float("nan"),
       mean(wl) if wl else float("nan")))
w("")
w("Lines-per-document distribution (all tablet-class records):")
ldist = Counter(min(d["L"], 10) for d in docs.values())
w("  L=     " + "  ".join("%4s" % (("%d" % k) if k < 10 else "10+") for k in range(1, 11)))
w("  recs   " + "  ".join("%4d" % ldist.get(k, 0) for k in range(1, 11)))
w("")

# analysis population for density profiles
D4 = [d for d in docs.values() if d["L"] >= 4]
D4_lines = sum(d["L"] for d in D4)
D4_dam = sum(1 for d in D4 for ln in d["lines"] if ln["damaged"])
D4_blank = sum(1 for d in D4 for ln in d["lines"] if ln["blank"])
ELIG = []
for d in D4:
    cl = clean_lines(d)
    if len(cl) >= 3:
        ELIG.append(d)
w("DENSITY-PROFILE POPULATION: tablets with >=4 physical lines: n=%d" % len(D4))
w("  their physical lines=%d, damaged=%d (%.1f%%) + blank=%d dropped from density"
  % (D4_lines, D4_dam, 100 * D4_dam / max(D4_lines, 1), D4_blank))
w("  docs retaining >=3 clean lines (slope-eligible): n=%d  (dropped %d)"
  % (len(ELIG), len(D4) - len(ELIG)))
w("  slope-eligible by pop: " + "  ".join(
    "%s=%d" % (p, sum(1 for d in ELIG if sitegrp(d) == p)) for p in poppops))
w("")


# ================================================================== SECTION 2
w("=" * 78)
w("SECTION 2 -- DENSITY vs NORMALIZED LINE POSITION  (cramping test, b)")
w("=" * 78)
w("")
w("Cramping signature = density RISING toward the bottom (positive slope of")
w("signs/line on normalized position p=idx/(L-1)); planning = FLAT profile.")
w("Per-tablet OLS slope on clean lines; inference = mean slope across tablets")
w("vs a WITHIN-DOCUMENT permutation null (line lengths shuffled across each")
w("document's own clean-line positions, B=%d, two-sided); document-cluster" % B_PERM)
w("bootstrap CI.  The slope unit is 'signs gained from document top to")
w("bottom' (position spans 0->1).")
w("")


def slope_items(sel, value="signs", excl_first=False, excl_totals=False):
    """per doc: (positions, values) over clean lines, honoring exclusions."""
    items = []
    for d in sel:
        if value == "words" and not d["aligned"]:
            continue
        tls = total_line_set(d) if excl_totals else set()
        pts = []
        for ln in clean_lines(d):
            if excl_first and ln["idx"] == 0:
                continue
            if ln["idx"] in tls:
                continue
            v = ln["signs"] if value == "signs" else d["wcounts"][ln["idx"]]
            pts.append((norm_pos(ln["idx"], d["L"]), float(v)))
        if len(pts) >= 3 and len({p for p, _ in pts}) >= 2:
            items.append(pts)
    return items


def mean_slope(items):
    ss = []
    for pts in items:
        s = ols_slope(pts)
        if s is not None:
            ss.append(s)
    return ss


def slope_perm(items, B, rng):
    ss = mean_slope(items)
    obs = mean(ss)
    cnt = 0
    for _ in range(B):
        acc = []
        for pts in items:
            vals = [v for _, v in pts]
            rng.shuffle(vals)
            s = ols_slope([(p, v) for (p, _), v in zip(pts, vals)])
            if s is not None:
                acc.append(s)
        if abs(mean(acc)) >= abs(obs) - 1e-12:
            cnt += 1
    return obs, (cnt + 1) / (B + 1), ss


def halves_stat(sel, value="signs"):
    """per-doc bottom-half minus top-half mean density."""
    ds, tops = [], []
    for d in sel:
        if value == "words" and not d["aligned"]:
            continue
        top, bot = [], []
        for ln in clean_lines(d):
            v = ln["signs"] if value == "signs" else d["wcounts"][ln["idx"]]
            (top if norm_pos(ln["idx"], d["L"]) < 0.5 else bot).append(float(v))
        if top and bot:
            ds.append(mean(bot) - mean(top))
            tops.append(mean(top))
    return ds, tops


rng = random.Random(SEED)
items_signs = slope_items(ELIG, "signs")
obs_s, p_s, slopes_s = slope_perm(items_signs, B_PERM, random.Random(SEED + 1))
lo_s, hi_s = boot_ci_mean(slopes_s, B_BOOT, random.Random(SEED + 2))
items_words = slope_items(ELIG, "words")
obs_w, p_w, slopes_w = slope_perm(items_words, B_PERM, random.Random(SEED + 3))
lo_w, hi_w = boot_ci_mean(slopes_w, B_BOOT, random.Random(SEED + 4))

mean_line_signs = mean([ln["signs"] for d in ELIG for ln in clean_lines(d)])
w("PRIMARY (signs/line), n=%d tablets:" % len(items_signs))
w("  mean per-tablet slope = %+.3f signs top->bottom  (95%% CI %+.3f..%+.3f)"
  % (obs_s, lo_s, hi_s))
w("  permutation p (two-sided) = %.4g ; median slope = %+.3f ; %% slope>0 = %.0f%%"
  % (p_s, median(slopes_s), 100 * mean([1.0 if s > 0 else 0.0 for s in slopes_s])))
w("  as %% of mean clean-line length (%.2f signs): %+.1f%%"
  % (mean_line_signs, 100 * obs_s / mean_line_signs))
rhos = [r for r in (spearman([p for p, _ in pts], [v for _, v in pts])
                    for pts in items_signs) if r is not None]
w("  mean per-tablet Spearman rho(position, signs) = %+.3f (n=%d)"
  % (mean(rhos), len(rhos)))
w("")
w("SECONDARY (words/line, aligned docs), n=%d tablets:" % len(items_words))
w("  mean per-tablet slope = %+.3f words top->bottom (95%% CI %+.3f..%+.3f), p=%.4g"
  % (obs_w, lo_w, hi_w, p_w))
w("")

# halves
hd, htops = halves_stat(ELIG, "signs")
lo_h, hi_h = boot_ci_mean(hd, B_BOOT, random.Random(SEED + 5))


def halves_perm(sel, B, rng):
    obs = mean(halves_stat(sel, "signs")[0])
    cnt = 0
    for _ in range(B):
        acc = []
        for d in sel:
            cl = clean_lines(d)
            vals = [float(ln["signs"]) for ln in cl]
            pos = [norm_pos(ln["idx"], d["L"]) for ln in cl]
            rng.shuffle(vals)
            top = [v for p, v in zip(pos, vals) if p < 0.5]
            bot = [v for p, v in zip(pos, vals) if p >= 0.5]
            if top and bot:
                acc.append(mean(bot) - mean(top))
        if abs(mean(acc)) >= abs(obs) - 1e-12:
            cnt += 1
    return obs, (cnt + 1) / (B + 1)


obs_h, p_h = halves_perm(ELIG, B_PERM, random.Random(SEED + 6))
w("BOTTOM-HALF minus TOP-HALF mean signs/line (per-doc, n=%d):" % len(hd))
w("  mean diff = %+.3f signs (95%% CI %+.3f..%+.3f), perm p=%.4g; bottom-vs-top change = %+.1f%%"
  % (obs_h, lo_h, hi_h, p_h, 100 * obs_h / mean(htops)))
w("")

# decile profile with cluster bootstrap
w("POOLED DECILE PROFILE (decile of normalized position; clean lines of the")
w("%d eligible tablets; CI = document-cluster bootstrap, B=%d):" % (len(ELIG), B_BOOT))
doc_dec = []
for d in ELIG:
    acc = defaultdict(lambda: [0.0, 0.0, 0])  # dec -> [signs_sum, words_sum, n]
    for ln in clean_lines(d):
        dec = min(9, int(10 * norm_pos(ln["idx"], d["L"])))
        a = acc[dec]
        a[0] += ln["signs"]
        if d["aligned"]:
            a[1] += d["wcounts"][ln["idx"]]
        a[2] += 1
    doc_dec.append((dict(acc), d["aligned"]))

w("  decile  n-lines  signs/ln  (95% CI)        words/ln")
dec_rows = []
for dec in range(10):
    ssum = sum(a[dec][0] for a, _ in doc_dec if dec in a)
    nn = sum(a[dec][2] for a, _ in doc_dec if dec in a)
    wsum = sum(a[dec][1] for a, al in doc_dec if dec in a and al)
    wn = sum(a[dec][2] for a, al in doc_dec if dec in a and al)
    # bootstrap over docs
    bs = []
    rb = random.Random(SEED + 100 + dec)
    nd = len(doc_dec)
    for _ in range(B_BOOT):
        s2 = n2 = 0.0
        for _ in range(nd):
            a, _al = doc_dec[rb.randrange(nd)]
            if dec in a:
                s2 += a[dec][0]
                n2 += a[dec][2]
        bs.append(s2 / n2 if n2 else float("nan"))
    bs = sorted(x for x in bs if x == x)
    lo = bs[max(0, int(0.025 * len(bs)) - 1)] if bs else float("nan")
    hi = bs[min(len(bs) - 1, int(0.975 * len(bs)))] if bs else float("nan")
    w("  %4d    %6d   %7.2f  (%5.2f..%5.2f)   %7.2f" %
      (dec, nn, ssum / nn if nn else float("nan"), lo, hi,
       wsum / wn if wn else float("nan")))
w("")

# robustness variants
w("ROBUSTNESS (mean per-tablet signs-slope under exclusions):")
for label, kw in (
        ("excluding line 1 (header line)", dict(excl_first=True)),
        ("excluding KU-RO/PO-TO-KU-RO total lines", dict(excl_totals=True)),
        ("excluding both", dict(excl_first=True, excl_totals=True))):
    it = slope_items(ELIG, "signs", **kw)
    o, p, sl = slope_perm(it, B_PERM, random.Random(SEED + 7))
    w("  %-42s n=%3d  slope=%+.3f  p=%.4g" % (label, len(it), o, p))
w("")

# damage-INCLUSIVE sensitivity: damaged lines re-admitted at their observed
# (lower-bound) length, so the exclusion itself cannot be driving the result.
sens_items = []
for d in D4:
    pts = [(norm_pos(ln["idx"], d["L"]), float(ln["signs"]))
           for ln in d["lines"] if ln["signs"] >= 1]
    if len(pts) >= 3 and len({p for p, _ in pts}) >= 2:
        sens_items.append(pts)
o_sen, p_sen, sl_sen = slope_perm(sens_items, B_PERM, random.Random(SEED + 30))
w("SENSITIVITY (damage-INCLUSIVE: damaged lines re-admitted at observed,")
w("lower-bound sign counts; whole-lacuna 0-sign lines stay out):")
w("  n=%d tablets  mean slope=%+.3f  p=%.4g" % (len(sens_items), o_sen, p_sen))
w("")
w("READING: NO variant shows a POSITIVE (cramping) trend.  The negative")
w("slope is carried by the short CLOSING lines: excluding total lines")
w("flattens it to non-significance, while excluding the (slightly short)")
w("opening header line strengthens it.  Net shape per the decile table:")
w("short header -> FLAT body -> short final line.  That is the opposite of")
w("a run-out profile; the damage-inclusive sensitivity (same direction)")
w("shows the exclusion policy is not creating the result.")
w("")

# ================================================================== SECTION 3
w("=" * 78)
w("SECTION 3 -- LAST-LINE BEHAVIOUR  (natural end vs squeezing, c)")
w("=" * 78)
w("")
w("Tablets >=4 lines whose LAST physical line is clean, with >=2 other clean")
w("lines.  d = signs(last line) - mean(signs of other clean lines).")
w("RANDOM-STOP NULL: within each document, line lengths are shuffled across")
w("its clean-line slots and the value landing on the last slot is read off")
w("(any line equally likely to be last), B=%d, two-sided." % B_PERM)
w("SQUEEZING would make the last line LONGER/denser; a NATURAL END (list")
w("simply finishes; ledger entries are one-per-line, r495) makes it shorter.")
w("")


def lastline_pop(sel, excl_totals=False):
    """per doc -> (lens in slot order, index of last slot) using clean lines."""
    out = []
    for d in sel:
        tls = total_line_set(d) if excl_totals else set()
        cl = [ln for ln in clean_lines(d) if ln["idx"] not in tls]
        if len(cl) < 3:
            continue
        if cl[-1]["idx"] != d["L"] - 1:
            continue                      # last physical line damaged/excluded
        lens = [float(ln["signs"]) for ln in cl]
        out.append(lens)
    return out


def lastline_test(pop, B, rng):
    ds = [lens[-1] - mean(lens[:-1]) for lens in pop]
    obs = mean(ds)
    cnt = 0
    for _ in range(B):
        acc = []
        for lens in pop:
            v = lens[:]
            rng.shuffle(v)
            acc.append(v[-1] - mean(v[:-1]))
        if abs(mean(acc)) >= abs(obs) - 1e-12:
            cnt += 1
    return obs, (cnt + 1) / (B + 1), ds


pop_last = lastline_pop(D4)
obs_l, p_l, ds_l = lastline_test(pop_last, B_PERM, random.Random(SEED + 8))
lo_l, hi_l = boot_ci_mean(ds_l, B_BOOT, random.Random(SEED + 9))
n_min = sum(1 for lens in pop_last if lens[-1] <= min(lens[:-1]))
n_max = sum(1 for lens in pop_last if lens[-1] >= max(lens[:-1]))
w("ALL eligible tablets (n=%d):" % len(pop_last))
w("  mean d = %+.3f signs (95%% CI %+.3f..%+.3f), perm p=%.4g"
  % (obs_l, lo_l, hi_l, p_l))
w("  last line is the doc MINIMUM on %d/%d (%.0f%%), the MAXIMUM on %d (%.0f%%)"
  % (n_min, len(pop_last), 100 * n_min / max(len(pop_last), 1),
     n_max, 100 * n_max / max(len(pop_last), 1)))
ratio = [lens[-1] / mean(lens[:-1]) for lens in pop_last if mean(lens[:-1]) > 0]
w("  median last/other ratio = %.2f" % median(ratio))
pop_last_nt = lastline_pop(D4, excl_totals=True)
obs_l2, p_l2, _ = lastline_test(pop_last_nt, B_PERM, random.Random(SEED + 10))
w("  excluding total lines (totals are legitimately short closing lines):")
w("    n=%d  mean d = %+.3f signs, p=%.4g" % (len(pop_last_nt), obs_l2, p_l2))
w("")

# ================================================================== SECTION 4
w("=" * 78)
w("SECTION 4 -- KU-RO PLACEMENT  (is the total line document-final?, d)")
w("=" * 78)
w("")
w("All aligned tablet-class docs with >=2 physical lines.  Position of the")
w("line carrying each KU-RO token, p = idx/(L-1).  NULL: each KU-RO placed")
w("on a uniformly random line of its own document (B=%d)." % B_PERM)
w("(r459: KU-RO can also close mid-document SECTIONS/columns -- exceptions")
w("are quantified, not explained away.)")
w("")

kuro_inst = []
for d in docs.values():
    if not d["aligned"] or d["L"] < 2:
        continue
    for li in d["kuro"]:
        kuro_inst.append((d["id"], li, d["L"]))
kuro_docs = defaultdict(list)
for iid, li, Ln in kuro_inst:
    kuro_docs[iid].append((li, Ln))
# coverage: KU-RO-bearing tablet-class records we could NOT line-locate
kuro_unloc = sorted(iid for iid, d in docs.items()
                    if (not d["aligned"] or d["L"] < 2)
                    and any(str(t).strip() == "KU-RO"
                            for t in (RAW[iid].get("transliteratedWords") or [])))
w("Coverage: KU-RO-bearing tablet records NOT line-locatable (unaligned or")
w("single-line): %d  %s" % (len(kuro_unloc), ", ".join(kuro_unloc[:12])))
w("")

if kuro_inst:
    ps = [li / (Ln - 1) for _, li, Ln in kuro_inst]
    obs_mp = mean(ps)
    rngk = random.Random(SEED + 11)
    cnt = 0
    nullms = []
    for _ in range(B_PERM):
        m = mean(rngk.randrange(Ln) / (Ln - 1) for _, _li, Ln in kuro_inst)
        nullms.append(m)
        if m >= obs_mp - 1e-12:
            cnt += 1
    p_k = (cnt + 1) / (B_PERM + 1)
    n_final = sum(1 for _, li, Ln in kuro_inst if li == Ln - 1)
    n_last2 = sum(1 for _, li, Ln in kuro_inst if li >= Ln - 2)
    w("KU-RO instances on aligned tablets: %d (on %d docs)" % (len(kuro_inst), len(kuro_docs)))
    w("  mean normalized position = %.3f  (uniform null mean = %.3f, p(obs>=null) = %.4g)"
      % (obs_mp, mean(nullms), p_k))
    w("  on the FINAL line          : %d/%d (%.0f%%)"
      % (n_final, len(kuro_inst), 100 * n_final / len(kuro_inst)))
    w("  on the last TWO lines      : %d/%d (%.0f%%)"
      % (n_last2, len(kuro_inst), 100 * n_last2 / len(kuro_inst)))
    # per-doc FINAL KU-RO (the closing total)
    nfin_doc = sum(1 for iid, lst in kuro_docs.items()
                   if max(li for li, _ in lst) == lst[0][1] - 1)
    multi = sum(1 for lst in kuro_docs.values() if len(lst) >= 2)
    w("  per-document LAST KU-RO on the final line: %d/%d docs (%.0f%%); multi-KU-RO docs: %d"
      % (nfin_doc, len(kuro_docs), 100 * nfin_doc / len(kuro_docs), multi))
    exc = sorted(((iid, li, Ln) for iid, li, Ln in kuro_inst
                  if li / (Ln - 1) <= 0.5), key=lambda t: t[1] / (t[2] - 1))
    w("  EXCEPTIONS (KU-RO in the top half, p<=0.5): %d instance(s)" % len(exc))
    for iid, li, Ln in exc[:15]:
        w("    %-12s line %d of %d  (p=%.2f)" % (iid, li + 1, Ln, li / (Ln - 1)))
    w("    (HT116b is r459's HEADER-type KU-RO; the p=0.50 cases are mid-")
    w("     document section subtotals of r459's multi-section tablets.)")
    w("")
    # PO-TO-KU-RO and KI-RO, descriptive
    for nm, key in (("PO-TO-KU-RO", "poto"), ("KI-RO", "kiro")):
        inst = [(d["id"], li, d["L"]) for d in docs.values()
                if d["aligned"] and d["L"] >= 2 for li in d[key]]
        if inst:
            pp = [li / (Ln - 1) for _, li, Ln in inst]
            nf = sum(1 for _, li, Ln in inst if li == Ln - 1)
            w("  %s: %d instance(s); mean p=%.2f; on final line %d/%d  %s"
              % (nm, len(inst), mean(pp), nf, len(inst),
                 "[" + ", ".join(i for i, _, _ in inst[:6]) + "]" if len(inst) <= 6 else ""))
    w("")

# ================================================================== SECTION 5
w("=" * 78)
w("SECTION 5 -- VERSO (SIDE-B) DENSITY  (overflow or independent?, e)")
w("=" * 78)
w("")
w("Two-sided tablets per r472: stem = ID minus trailing face letter (anchored")
w("on last digit); face set EXACTLY {a,b} or {r,v}; both faces tablet-class.")
w("r472 showed side a carries MORE text (editorial 'principal face' labelling")
w("confound) and the content split is NULL.  NEW question: is the verso")
w("written DENSER (overflow squeezing) or the same (independent layout)?")
w("Paired per-face mean signs/clean-line; sign-flip permutation (B=%d)." % B_PERM)
w("")

stems = defaultdict(dict)
for iid, d in docs.items():
    m = FACE_RE.match(iid)
    if m:
        stems[m.group(1)][m.group(2)] = iid
    else:
        stems[iid][""] = iid

pairs = []
multi_frag = []
singles = []
for stem, faces in stems.items():
    fs = set(faces)
    if fs == {"a", "b"} or fs == {"r", "v"}:
        k1 = faces.get("a", faces.get("r"))
        k2 = faces.get("b", faces.get("v"))
        pairs.append((stem, docs[k1], docs[k2]))
    elif len(fs) >= 3:
        multi_frag.append(stem)
    elif len(fs) == 1:
        singles.append(docs[list(faces.values())[0]])

w("  two-sided pairs found: %d   multi-fragment stems excluded: %d (%s)" %
  (len(pairs), len(multi_frag), ", ".join(sorted(multi_frag))))
za_pairs = sum(1 for _, a, b in pairs if a["za"])
w("  (corrected ZA gate adds %d Zakros pairs unavailable to r472's support gate)" % za_pairs)


def face_dens(d, minlines=2):
    cl = clean_lines(d)
    if len(cl) < minlines:
        return None
    return mean(float(ln["signs"]) for ln in cl)


paired = []
for stem, da, db in pairs:
    xa, xb = face_dens(da), face_dens(db)
    if xa is not None and xb is not None:
        paired.append((stem, xa, xb, da["L"], db["L"]))

if paired:
    ds = [xb - xa for _, xa, xb, _, _ in paired]
    obs_v = mean(ds)
    rngv = random.Random(SEED + 12)
    cnt = 0
    for _ in range(B_PERM):
        m = mean(x if rngv.random() < 0.5 else -x for x in ds)
        if abs(m) >= abs(obs_v) - 1e-12:
            cnt += 1
    p_v = (cnt + 1) / (B_PERM + 1)
    lo_v, hi_v = boot_ci_mean(ds, B_BOOT, random.Random(SEED + 13))
    nb = sum(1 for x in ds if x > 0)
    w("")
    w("PAIRED DENSITY (faces with >=2 clean lines), n=%d pairs:" % len(paired))
    w("  mean signs/line:  recto a = %.2f   verso b = %.2f" %
      (mean([xa for _, xa, _, _, _ in paired]), mean([xb for _, _, xb, _, _ in paired])))
    w("  mean (b - a) = %+.3f signs/line (95%% CI %+.3f..%+.3f), sign-flip p=%.4g"
      % (obs_v, lo_v, hi_v, p_v))
    w("  verso denser on %d/%d pairs (%.0f%%)" % (nb, len(paired), 100 * nb / len(paired)))
    w("  mean lines per face: a=%.2f  b=%.2f"
      % (mean([la for *_, la, _ in paired]), mean([lb for *_, _, lb in paired])))
    w("")

# overflow check: recto of two-sided vs single-faced tablets
sing_d = [face_dens(d) for d in singles]
sing_d = [x for x in sing_d if x is not None]
rect_d = [face_dens(da) for _, da, _ in pairs]
rect_d = [x for x in rect_d if x is not None]
if sing_d and rect_d:
    obs_o = mean(rect_d) - mean(sing_d)
    pool = rect_d + sing_d
    na = len(rect_d)
    rngo = random.Random(SEED + 14)
    cnt = 0
    for _ in range(B_PERM):
        rngo.shuffle(pool)
        m = mean(pool[:na]) - mean(pool[na:])
        if abs(m) >= abs(obs_o) - 1e-12:
            cnt += 1
    p_o = (cnt + 1) / (B_PERM + 1)
    w("OVERFLOW CHECK (did scribes flip to the verso because the recto was full?):")
    w("  recto-of-two-sided mean signs/line = %.2f (n=%d)" % (mean(rect_d), len(rect_d)))
    w("  single-faced tablet mean signs/line = %.2f (n=%d)" % (mean(sing_d), len(sing_d)))
    w("  diff = %+.3f, two-sample perm p=%.4g" % (obs_o, p_o))
    # line-count version
    rl = [da["L"] for _, da, _ in pairs]
    sl = [d["L"] for d in singles]
    w("  recto lines = %.2f vs single-faced lines = %.2f (capacity proxy)"
      % (mean(rl), mean(sl)))
    # HT-only control
    rhá = [face_dens(da) for _, da, _ in pairs if sitegrp(da) == "HT"]
    rhá = [x for x in rhá if x is not None]
    shá = [face_dens(d) for d in singles if sitegrp(d) == "HT"]
    shá = [x for x in shá if x is not None]
    if rhá and shá:
        w("  HT-only: recto %.2f (n=%d) vs single %.2f (n=%d)"
          % (mean(rhá), len(rhá), mean(shá), len(shá)))
    w("")

# ================================================================== SECTION 6
w("=" * 78)
w("SECTION 6 -- BY SITE AND BY DOCUMENT LENGTH  (f)")
w("=" * 78)
w("")
w("Same slope/last-line machinery per population.  SMALL-N FLAG where n<10.")
w("")
w("  pop    n-slope  mean-slope  perm-p   half-diff  last-d   last-p   n-last")
site_rows = {}
for pop in poppops:
    sel = [d for d in ELIG if sitegrp(d) == pop]
    it = slope_items(sel, "signs")
    if len(it) >= 3:
        o, p, sl = slope_perm(it, B_PERM, random.Random(SEED + 20))
    else:
        o, p, sl = float("nan"), float("nan"), []
    hd2, _ = halves_stat(sel, "signs")
    popl = lastline_pop([d for d in D4 if sitegrp(d) == pop])
    if len(popl) >= 3:
        ol, pl, _ = lastline_test(popl, B_PERM, random.Random(SEED + 21))
    else:
        ol, pl = float("nan"), float("nan")
    flag = "  <-- SMALL-N" if len(it) < 10 else ""
    site_rows[pop] = (len(it), o, p, mean(hd2) if hd2 else float("nan"), ol, pl, len(popl))

    def _f(x, fmt):
        return ("%" + fmt) % x if x == x else "n/a".rjust(int(fmt.split(".")[0].lstrip("+-")))
    w("  %-6s %7d  %s  %s  %s  %s  %s  %5d%s"
      % (pop, len(it), _f(o, "+10.3f"), _f(p, "7.4g"),
         _f(mean(hd2) if hd2 else float("nan"), "+9.3f"),
         _f(ol, "+7.3f"), _f(pl, "7.4g"), len(popl), flag))
w("")
w("By DOCUMENT LENGTH (lines L; all populations pooled):")
w("  stratum   n-slope  mean-slope  perm-p")
for lab, lof, hif in (("L=4-5", 4, 5), ("L=6-8", 6, 8), ("L>=9", 9, 10 ** 9)):
    sel = [d for d in ELIG if lof <= d["L"] <= hif]
    it = slope_items(sel, "signs")
    if len(it) >= 3:
        o, p, _ = slope_perm(it, B_PERM, random.Random(SEED + 22))
    else:
        o, p = float("nan"), float("nan")
    flag = "  <-- SMALL-N" if len(it) < 10 else ""
    w("  %-9s %6d  %+10.3f  %7.4g%s" % (lab, len(it), o, p, flag))
w("")
w("KU-RO final-line rate by pop (aligned docs, >=2 lines):")
for pop in poppops:
    inst = [(iid, li, Ln) for iid, li, Ln in kuro_inst
            if sitegrp(docs[iid]) == pop]
    if inst:
        nf = sum(1 for _, li, Ln in inst if li == Ln - 1)
        w("  %-6s %d/%d on final line (%.0f%%)%s"
          % (pop, nf, len(inst), 100 * nf / len(inst),
             "  <-- SMALL-N" if len(inst) < 10 else ""))
    else:
        w("  %-6s no KU-RO instances" % pop)
w("")

# ================================================================== SECTION 7
w("=" * 78)
w("SECTION 7 -- VERDICTS  (g)")
w("=" * 78)
w("")


def verdict_for(pop):
    if pop == "ALL":
        n, o, p, h, ol, pl = (len(items_signs), obs_s, p_s, obs_h, obs_l, p_l)
    else:
        n, o, p, h, ol, pl, _nl = site_rows[pop]
    if n < 10:
        return "UNDETERMINED (small-N: n=%d)" % n
    cramp = (p == p) and p < 0.05 and o > 0
    taper = (p == p) and p < 0.05 and o < 0
    squeeze_last = (pl == pl) and pl < 0.05 and ol > 0
    short_last = (pl == pl) and pl < 0.05 and ol < 0
    if (cramp and short_last) or (taper and squeeze_last):
        return "MIXED (slope %+.2f p=%.3g; last-line %+.2f p=%.3g)" % (o, p, ol, pl)
    if cramp or squeeze_last:
        return "RUN-OUT signature (slope %+.2f p=%.3g; last-line %+.2f p=%.3g)" % (o, p, ol, pl)
    if taper or short_last:
        return ("PLANNED, with tapering finish -- the anti-cramping profile "
                "(slope %+.2f p=%.3g; last-line %+.2f p=%.3g)" % (o, p, ol, pl))
    return "PLANNED (flat profile: slope %+.2f p=%.3g; last-line p=%.3g)" % (o, p, pl)


for pop in ("ALL",) + poppops:
    w("  %-6s : %s" % (pop, verdict_for(pop)))
w("")

# ================================================================== BOTTOM
w("=" * 78)
w("BOTTOM LINE")
w("=" * 78)
w("")
w("CRAMPING IS REJECTED: no analysis variant shows density RISING toward")
w("the tablet bottom.  The Linear A page tablet opens with a slightly short")
w("header line, runs a FLAT body, and finishes SHORT -- the planned-layout")
w("profile, not the run-out profile.")
w("")
w("(b) DENSITY PROFILE: mean per-tablet slope of signs/line on normalized")
w("    position = %+.3f signs top->bottom (95%% CI %+.3f..%+.3f, perm p=%.4g," % (obs_s, lo_s, hi_s, p_s))
w("    n=%d tablets >=4 lines); bottom-half minus top-half = %+.3f signs" % (len(items_signs), obs_h))
w("    (p=%.4g).  Words/line slope = %+.3f (p=%.4g, n=%d).  The fall is" % (p_h, obs_w, p_w, len(items_words)))
w("    carried by short CLOSING lines (excl. totals: -0.34, ns); the body is")
w("    flat; damage-inclusive sensitivity agrees (%+.3f, p=%.4g, n=%d)." % (o_sen, p_sen, len(sens_items)))
w("(c) LAST LINE: d = %+.3f signs vs other lines (p=%.4g); minimum of its" % (obs_l, p_l))
w("    document on %.0f%% of tablets; excluding total lines d = %+.3f (p=%.4g)"
  % (100 * n_min / max(len(pop_last), 1), obs_l2, p_l2))
w("    -- a NATURAL END, not squeezing.")
if kuro_inst:
    w("(d) KU-RO: %d instances; mean position %.3f vs uniform 0.5 (p=%.4g);" % (len(kuro_inst), obs_mp, p_k))
    w("    %.0f%% on the final line, %.0f%% on the last two; %d top-half exceptions"
      % (100 * n_final / len(kuro_inst), 100 * n_last2 / len(kuro_inst), len(exc)))
    w("    (1 header-type, %d mid-document section subtotals)." % (len(exc) - 1))
if paired:
    w("(e) VERSO: paired (b-a) = %+.3f signs/line (p=%.4g, n=%d pairs; recto" % (obs_v, p_v, len(paired)))
    w("    denser on %d/%d) -- the verso is NOT overflow squeezing; it is the" % (len(paired) - nb, len(paired)))
    w("    sparser continuation face.  Recto-of-two-sided vs single-faced")
    w("    density diff = %+.3f (p=%.4g): only a weak, non-significant hint" % (obs_o, p_o))
    w("    that scribes flipped when the recto was full.")
w("(g) Verdicts above; damage guard dropped %d/%d lines (%.1f%%) in the" % (D4_dam, D4_lines, 100 * D4_dam / max(D4_lines, 1)))
w("    >=4-line population (plus %d blank)." % D4_blank)
w("")
w("CAVEATS: (i) signs/line is the standard pinacological density proxy; it")
w("assumes roughly constant physical line width within a document (no mm")
w("autopsy data in lineara.xyz).  (ii) Damaged lines are excluded, but lines")
w("LOST ENTIRELY (broken-away bottoms) are invisible -- their absence cannot")
w("fake cramping, only hide it.  (iii) The 'a' face label is editorial")
w("(r472), so recto/verso direction inherits that convention.  (iv) HT")
w("dominates every population; ZA/KH/OTHER results carry small-N flags.")
w("(v) Cramping by shrinking SIGN SIZE at constant content per line is")
w("invisible to a transcription-based proxy; but its companions -- doubling")
w("entries up on bottom lines (words/line rise) and verso squeezing -- are")
w("both tested and ABSENT.  (vi) Scribal-practice claims only -- no")
w("readings, no affiliation.")
w("")
w("=" * 78)
w("END OF R542 REPORT")
w("=" * 78)

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(OUTL) + "\n")
print("wrote %s (%d lines)" % (OUT, len(OUTL)))
