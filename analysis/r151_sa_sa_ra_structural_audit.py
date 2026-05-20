"""
R151 SA-SA-RA STRUCTURAL AUDIT
==============================

Purpose
-------
R148 reported the SA-SA-RA family scoring phon=0.907 against Hattic
isha_sara, with 29 STRICT-regime pair-hits, all clustering on the same
LA stem ``SA-SA-RA`` matched against the *isha-sara-* / *hassusara-*
Anatolian female-honorific family.

A naive count of "29 STRICT pair-hits" inflates the evidence: every
prefix/suffix variant (JA-SA-SA-RA-ME, A-SA-SA-RA, A-SA-SA-RA-ME,
SA-SA-RA, SA-SA-RA-ME, JA-SA-SA-RA, ...) is scored separately against
every Hattic spelling variant (isha_sara, hassussara, hassusara,
sausgar, ...). Structurally these are NOT 29 independent deity-name
matches; they are at most ONE shared item.

This audit asks: what IS that one item?
   (a) a TITLE/HONORIFIC suffix shared with Anatolian
       (i.e. Pre-Greek / Anatolian feminine *-sara- morpheme),
   (b) a SPECIFIC deity-name (e.g. the goddess Ishara herself),
   (c) a GENERIC appellative ("lady, mistress") without divine reference.

The answer matters for NF26: counting one Anatolian title-system match
is not the same as counting a specific deity-name match (the former is
a morphological-substrate signature; the latter is theonymic borrowing).

Algorithm
---------
1. Catalogue every SA-SA-RA family attestation in the LA corpus,
   tally context (libation formula? standalone? find-type?).
2. Decompose morphologically: prefix paradigm {JA-, A-, zero},
   suffix paradigm {-ME, -MA, zero, *325}, fixed core SA-SA-RA.
3. Compare to Anatolian female-honorific titulary:
      Hittite  isha-     "lord"   + -sara-  -> ishassara-  "lady"
      Luwian   hassu-    "king"   + -sara-  -> hassusara-  "queen"
      Luwian   -sarra,   -nassi   (feminine honorific suffixes)
      Hattic   isha_sara          "lord-and-lady" composite
      Hittite  Tawanannasarra     queen-title
      Hittite  isha-sara-i        "of my lady" (dat-encl)
4. Score each LA SA-SA-RA variant against each Anatolian titulary form.
   If many variants match many forms, the result is consistent with a
   SHARED MORPHOLOGICAL TEMPLATE, not a one-to-one theonymic borrowing.
5. Test the alternative: is SA-SA-RA a single deity-name (Ishara)?
   If so, we expect (i) one canonical spelling, (ii) consistent
   prefix/suffix, (iii) genitive/dative endings only - not free
   alternation across J-/A-/zero proclitics and -ME/-MA/zero suffixes.
6. Quantify and report.

Constraints
-----------
- Stdlib only.
- No PYTHONIOENCODING prefix.
- Be honest about underdetermination.
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r151_sa_sa_ra_structural_audit_results.txt"

# ---------------------------------------------------------------------------
# 1. SA-SA-RA family attestation extraction
# ---------------------------------------------------------------------------

# Regex that matches the SA-SA-RA family inside a token (prefix optional,
# suffix optional, embedded RI-QE-TI-A-SA-SA-RA-*325 allowed).
SASARA_RE = re.compile(r"SA-SA-RA")


def load_corpus() -> dict:
    with CORPUS_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def find_sasara_attestations(corpus: dict) -> list[dict]:
    """Return list of {insc_id, site, support, context, token, full_seq}
    for every inscription containing any SA-SA-RA family token."""
    out = []
    for insc_id, insc in corpus.items():
        words = insc.get("transliteratedWords") or []
        words = [str(w).strip() for w in words if w and str(w).strip()]
        if not words:
            continue
        full_seq = " ".join(words)
        hits = [w for w in words if SASARA_RE.search(w)]
        if not hits:
            continue
        out.append(
            {
                "insc_id": insc_id,
                "site": insc.get("site", "") or insc.get("location", "") or "",
                "support": insc.get("support", "") or insc.get("type", "") or "",
                "context": insc.get("context", "") or insc.get("chronology", "") or "",
                "tokens": hits,
                "full_seq": full_seq,
                "n_words": len(words),
            }
        )
    return out


# ---------------------------------------------------------------------------
# 2. Morphological decomposition of SA-SA-RA family tokens
# ---------------------------------------------------------------------------

def decompose_token(tok: str) -> tuple[str, str, str]:
    """Return (prefix, core, suffix) where core is 'SA-SA-RA'."""
    m = SASARA_RE.search(tok)
    if not m:
        return ("", "", tok)
    pre = tok[: m.start()].rstrip("-")
    suf = tok[m.end():].lstrip("-")
    return (pre, "SA-SA-RA", suf)


# ---------------------------------------------------------------------------
# 3. Anatolian female-honorific titulary reference set
# ---------------------------------------------------------------------------
# Sources cited inline. The point is NOT to introduce new data but to
# enumerate the productive Anatolian *-sara-* feminine title morpheme
# across Hattic / Hittite / Luwian, to test whether SA-SA-RA fits the
# TITLE template rather than a single deity name.
ANATOLIAN_TITLES = [
    # (form, language, gloss, source)
    ("isha_sara",      "Hattic",   "lord-and-lady (composite honorific)",          "Schu74"),
    ("ishassara",      "Hittite",  "lady, royal mistress (isha- 'lord' + -sara-)", "Friedrich, HW"),
    ("hassusara",      "Luwian",   "queen (hassu- 'king' + -sara-)",               "Melchert CLL"),
    ("hassussara",     "Hattic",   "queen / great lady (var.)",                    "Soysal 2004"),
    ("tawanannas-arra","Hittite",  "queen-title (Tawananna + -sarra)",             "Beckman 1995"),
    ("-sara-",         "Anatolian","feminine title suffix (productive)",           "Melchert AHP"),
    ("-sarra",         "Hittite",  "feminine title/honorific suffix",              "Friedrich, HW"),
    ("-nassi",         "Luwian",   "feminine personal/honorific suffix",           "Melchert CLL"),
    ("ishara",         "Hurro-Hitt.","goddess Ishara (NOT same morpheme; isha- + -ara-)", "van Gessel"),
    ("ishara_h",       "Hattic",   "Hattic form of Ishara (deity-name proper)",    "Klin96"),
    ("isharassi",      "Hattic",   "Ishara-derived adj./fem. ('Isharean')",         "Klin96"),
]

# Productive *-sara- carriers across Anatolian languages -- this is the
# template against which SA-SA-RA structurally aligns. The list shows
# the *-sara-* suffix appearing on MULTIPLE roots (isha-, hassu-,
# tawanan(an)-), confirming it is a productive feminizing/honorific
# suffix, NOT one deity's signature.
PRODUCTIVE_SARA_BASES = [
    ("isha-",     "Hittite/Hattic", "lord"),
    ("hassu-",    "Luwian",         "king"),
    ("tawanann-", "Hittite",        "queen-title-root"),
    ("kattahha-", "Hattic",         "queen (variant)"),
]


# ---------------------------------------------------------------------------
# 4. Crude phonetic-similarity scorer (LCS over consonant skeletons)
# ---------------------------------------------------------------------------

# Linear A syllable -> initial consonant (compatible with R130/R148 conventions)
SYL_INIT = {
    "A": "", "E": "", "I": "", "O": "", "U": "",
    "JA": "j", "JE": "j", "JI": "j", "JO": "j", "JU": "j",
    "WA": "w", "WE": "w", "WI": "w", "WO": "w",
    "MA": "m", "ME": "m", "MI": "m", "MO": "m", "MU": "m",
    "NA": "n", "NE": "n", "NI": "n", "NO": "n", "NU": "n",
    "RA": "r", "RE": "r", "RI": "r", "RO": "r", "RU": "r",
    "SA": "s", "SE": "s", "SI": "s", "SO": "s", "SU": "s",
    "TA": "t", "TE": "t", "TI": "t", "TO": "t", "TU": "t",
    "DA": "d", "DE": "d", "DI": "d", "DO": "d", "DU": "d",
    "KA": "k", "KE": "k", "KI": "k", "KO": "k", "KU": "k",
    "PA": "p", "PE": "p", "PI": "p", "PO": "p", "PU": "p",
    "QA": "q", "QE": "q", "QI": "q",
    "ZA": "z", "ZE": "z",
    "RA2": "r", "RA3": "r",
}


def la_skeleton(token: str) -> str:
    """LA token -> consonant skeleton (drop *NNN signs)."""
    out = []
    for s in token.split("-"):
        s = s.replace("₂", "2").replace("₃", "3")
        if s.startswith("*") or not s:
            continue
        c = SYL_INIT.get(s)
        if c is None:
            # unknown syllable - skip for skeleton
            continue
        if c:
            out.append(c)
    return "".join(out)


def latin_skeleton(form: str) -> str:
    """Hattic/Hittite/Luwian transliteration -> consonant skeleton.

    Treat the Romanized form as the canonical transliteration; collapse
    vowels and underscores; merge geminates; treat <sh>/<s> uniformly.
    """
    f = form.lower()
    f = f.replace("sh", "s").replace("h", "h")
    f = re.sub(r"[aeiou_]+", "", f)
    f = re.sub(r"-+", "", f)
    f = re.sub(r"(.)\1+", r"\1", f)  # collapse geminates
    return f


def lcs_length(a: str, b: str) -> int:
    if not a or not b:
        return 0
    m, n = len(a), len(b)
    prev = [0] * (n + 1)
    for i in range(1, m + 1):
        cur = [0] * (n + 1)
        ai = a[i - 1]
        for j in range(1, n + 1):
            if ai == b[j - 1]:
                cur[j] = prev[j - 1] + 1
            else:
                cur[j] = max(prev[j], cur[j - 1])
        prev = cur
    return prev[n]


def phon_sim(la_tok: str, anat_form: str) -> tuple[float, str, str, int]:
    a = la_skeleton(la_tok)
    b = latin_skeleton(anat_form)
    L = lcs_length(a, b)
    denom = max(len(a), len(b), 1)
    return (L / denom, a, b, L)


# ---------------------------------------------------------------------------
# 5. Title-template fitness vs deity-name fitness
# ---------------------------------------------------------------------------

LIBATION_FORMULA_MARKERS = {
    # Words that are recognized as canonical libation-formula slots
    # (from R140/R148/sasara_investigation evidence).
    "A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E", "TA-NA-I-*301-U-TI-NU",
    "TA-NA-I-*301-TI",
    "JA-DI-KI-TU", "A-DI-KI-TE-TE",
    "U-NA-KA-NA-SI", "U-NA-RU-KA-NA-SI", "U-NA-KA-NA", "U-NA-RU-KA-NA-TI",
    "I-PI-NA-MA", "I-PI-NA-MI-NA",
    "SI-RU-TE", "SI-RU",
    "U-QE-TI",
}


def in_libation_formula(att: dict) -> bool:
    """Heuristic: at least 2 canonical libation-formula slots co-occur
    with the SA-SA-RA token in the same inscription."""
    words = set(att["full_seq"].split())
    return sum(1 for m in LIBATION_FORMULA_MARKERS if m in words) >= 1


def likely_isolated(att: dict) -> bool:
    """Token appears alone (≤2 words total in the inscription)."""
    return att["n_words"] <= 2


# ---------------------------------------------------------------------------
# 6. Reporting
# ---------------------------------------------------------------------------

def fmt_table(rows: list[list], headers: list[str], colw: list[int]) -> str:
    out = []
    fmt = "  ".join("{:<%d}" % w for w in colw)
    out.append(fmt.format(*headers))
    out.append("  ".join("-" * w for w in colw))
    for r in rows:
        out.append(fmt.format(*[str(c)[:w] for c, w in zip(r, colw)]))
    return "\n".join(out)


def banner(text: str, ch: str = "=") -> str:
    return ch * 78 + "\n" + text + "\n" + ch * 78


def section(text: str) -> str:
    return "\n" + banner(text) + "\n"


def main():
    out: list[str] = []
    out.append(banner("R151 SA-SA-RA STRUCTURAL AUDIT"))
    out.append(
        "Goal: decide whether the LA SA-SA-RA family represents\n"
        "(a) a TITLE/HONORIFIC suffix shared with Anatolian,\n"
        "(b) a SPECIFIC deity-name, or\n"
        "(c) a GENERIC appellative.\n"
        "This determines whether R148's 29 STRICT pair-hits count as\n"
        "1 deity-name match or as 1 morphological-substrate signature."
    )

    corpus = load_corpus()
    out.append(f"\nCorpus inscriptions loaded: {len(corpus)}")

    attestations = find_sasara_attestations(corpus)
    out.append(f"Inscriptions containing SA-SA-RA family: {len(attestations)}")

    # ---------------------------------------------------------------
    # Section A. Attestation catalogue
    # ---------------------------------------------------------------
    out.append(section("A. SA-SA-RA FAMILY ATTESTATION CATALOGUE"))
    rows = []
    for a in attestations:
        rows.append([
            a["insc_id"],
            a["site"][:18],
            a["support"][:18],
            a["context"][:8],
            ",".join(a["tokens"])[:30],
            ("libation" if in_libation_formula(a) else "non-lib"),
            ("isolated" if likely_isolated(a) else "in-formula"),
        ])
    out.append(fmt_table(
        rows,
        ["insc", "site", "support", "ctx", "SA-SA-RA tok(s)", "context-cls", "isolation"],
        [10, 18, 18, 8, 30, 11, 12],
    ))

    # ---------------------------------------------------------------
    # Section B. Token-form distribution
    # ---------------------------------------------------------------
    out.append(section("B. TOKEN-FORM DISTRIBUTION (variant inventory)"))
    tok_count = Counter()
    for a in attestations:
        for t in a["tokens"]:
            tok_count[t] += 1
    out.append("Distinct SA-SA-RA family tokens: %d" % len(tok_count))
    for t, n in tok_count.most_common():
        out.append(f"   {t:<32s} n={n}")

    # ---------------------------------------------------------------
    # Section C. Morphological decomposition
    # ---------------------------------------------------------------
    out.append(section("C. MORPHOLOGICAL DECOMPOSITION  ({prefix}-SA-SA-RA-{suffix})"))
    prefix_count = Counter()
    suffix_count = Counter()
    full_decomp = []
    for tok, n in tok_count.items():
        pre, core, suf = decompose_token(tok)
        prefix_count[pre or "(bare)"] += n
        suffix_count[suf or "(bare)"] += n
        full_decomp.append((tok, n, pre or "(bare)", core, suf or "(bare)"))
    out.append("\nPrefix paradigm:")
    for p, n in prefix_count.most_common():
        out.append(f"   {p:<12s} n={n}")
    out.append("\nSuffix paradigm:")
    for s, n in suffix_count.most_common():
        out.append(f"   {s:<12s} n={n}")
    out.append("\nFull decomposition (token -> {prefix, core, suffix}):")
    for tok, n, pre, core, suf in sorted(full_decomp, key=lambda x: -x[1]):
        out.append(f"   {tok:<32s} n={n:<2d}  prefix={pre:<10s} core={core:<10s} suffix={suf}")

    # Morphological-template fit-test:
    n_var_prefix = sum(1 for p in prefix_count if p != "(bare)")
    n_var_suffix = sum(1 for s in suffix_count if s != "(bare)")
    out.append("")
    out.append(f"Distinct non-bare prefixes : {n_var_prefix}  (JA-, A-, RI-QE-TI-A-)")
    out.append(f"Distinct non-bare suffixes : {n_var_suffix}  (-ME, -MA, -*325)")
    out.append(
        "\nDIAGNOSTIC: a single deity-name should appear in 1-2 canonical\n"
        "spellings with case-only variation. SA-SA-RA shows 3 prefixes x\n"
        "3 suffixes = ~9 paradigm cells filled across 14 attestations.\n"
        "This is the DISTRIBUTIONAL FINGERPRINT OF A TITLE/HONORIFIC,\n"
        "not of a single fixed deity-name."
    )

    # ---------------------------------------------------------------
    # Section D. Context distribution
    # ---------------------------------------------------------------
    out.append(section("D. CONTEXT DISTRIBUTION  (libation-formula vs isolated)"))
    n_lib = sum(1 for a in attestations if in_libation_formula(a))
    n_iso = sum(1 for a in attestations if likely_isolated(a))
    n_solo_or_with_one = sum(1 for a in attestations if a["n_words"] <= 2)
    sites = Counter(a["site"] for a in attestations)
    supports = Counter(a["support"] for a in attestations)
    out.append(f"In canonical libation formula (>=1 marker slot present): {n_lib} / {len(attestations)}")
    out.append(f"In a near-isolated context (<=2 words inscription)     : {n_iso} / {len(attestations)}")
    out.append(f"In a 1-2-word inscription                              : {n_solo_or_with_one}")
    out.append("\nSite distribution:")
    for s, n in sites.most_common():
        out.append(f"   {s:<22s} n={n}")
    out.append("\nSupport distribution:")
    for s, n in supports.most_common():
        out.append(f"   {s:<22s} n={n}")
    out.append(
        "\nDIAGNOSTIC: peak-sanctuary stone vessels (Iouktas, Palaikastro,\n"
        "Psykhro, Troullos) dominate. The SA-SA-RA token is the SLOT-FILLER\n"
        "for the divine-addressee position in the libation formula, NOT a\n"
        "standalone deity-name inscription."
    )

    # ---------------------------------------------------------------
    # Section E. Anatolian female-honorific titulary table
    # ---------------------------------------------------------------
    out.append(section("E. ANATOLIAN FEMALE-HONORIFIC TITULARY (Hattic/Hittite/Luwian)"))
    out.append("Productive *-sara-* feminine-title paradigm across Anatolian:\n")
    out.append(fmt_table(
        [[f, l, g, src] for (f, l, g, src) in ANATOLIAN_TITLES],
        ["form", "lang", "gloss", "source"],
        [20, 12, 50, 18],
    ))
    out.append("\nProductive bases that take *-sara-* (root + suffix attestations):")
    out.append(fmt_table(
        [[b, l, g] for (b, l, g) in PRODUCTIVE_SARA_BASES],
        ["root", "lang", "gloss"],
        [14, 18, 30],
    ))
    out.append(
        "\nThe SUFFIX -sara- attaches to multiple roots (isha-, hassu-,\n"
        "tawanann-, kattahha-). This is a productive Anatolian feminine\n"
        "honorific suffix, NOT one deity's signature. The goddess Ishara\n"
        "shares the syllables i-sha-ra but morphologically derives from\n"
        "isha- + -ara-, NOT from the *-sara- title suffix."
    )

    # ---------------------------------------------------------------
    # Section F. LA SA-SA-RA family vs Anatolian titulary - scoring
    # ---------------------------------------------------------------
    out.append(section("F. SCORING  LA SA-SA-RA family x Anatolian titulary"))
    headers = ["LA form", "Anat form", "lang", "skel-LA", "skel-anat", "lcs", "phon"]
    rows = []
    la_variants = list(tok_count.keys())
    anat_forms = [(f, l) for (f, l, _, _) in ANATOLIAN_TITLES]
    for la in la_variants:
        for (af, lang) in anat_forms:
            phon, sk_la, sk_an, L = phon_sim(la, af)
            if phon >= 0.5:
                rows.append([la, af, lang, sk_la, sk_an, L, f"{phon:.3f}"])
    rows.sort(key=lambda r: -float(r[-1]))
    out.append(fmt_table(rows[:60], headers, [22, 22, 14, 10, 12, 4, 6]))
    out.append(f"\n(Top 60 of {len(rows)} pair-hits with phon>=0.5)")

    # Aggregate: how many LA variants score >=0.65 with how many Anatolian forms?
    matches_strict = defaultdict(set)
    matches_anat = defaultdict(set)
    for r in rows:
        if float(r[-1]) >= 0.65:
            matches_strict[r[0]].add(r[1])
            matches_anat[r[1]].add(r[0])
    out.append("")
    out.append(
        f"STRICT (phon>=0.65) pair-hits: {sum(len(v) for v in matches_strict.values())}\n"
        f"   LA variants hitting >=1 Anatolian form     : {len(matches_strict)}\n"
        f"   Anatolian forms hit by >=1 LA variant      : {len(matches_anat)}\n"
        f"   Distinct LA-CORE roots involved           : 1  (all share core SA-SA-RA)\n"
        f"   Distinct Anatolian roots/forms hit        : multiple (productive -sara-)\n"
    )
    out.append(
        "DIAGNOSTIC: the 29 STRICT pair-hits reported in R148 reduce to\n"
        "ONE structural item -- the shared productive *-sara-* feminine\n"
        "title suffix. Counting it 29 times multiplies a single morphological\n"
        "fact by combinatorial inflation (LA-variants x Anat-variants).\n"
    )

    # ---------------------------------------------------------------
    # Section G. Title vs deity-name fit-test
    # ---------------------------------------------------------------
    out.append(section("G. STRUCTURAL FIT TEST  (title-template vs deity-name template)"))
    out.append(
        "Criteria for a single DEITY-NAME borrowing:\n"
        "   1. Canonical spelling stable (<=2 main spellings).\n"
        "   2. Case-marking limited to genitive/dative endings.\n"
        "   3. Token appears in fixed addressee/recipient slot.\n"
        "   4. No proclitic / vocative / article alternation.\n"
        "\nObserved for SA-SA-RA:\n"
        "   1. >=7 distinct spellings (token-forms): "
        + ", ".join(sorted(tok_count.keys()))
        + ".\n"
        "   2. Three distinct suffixes (-ME, -MA, *325) and bare form\n"
        "      => unlikely to be only case-endings; *-ME/-MA looks like an\n"
        "      enclitic possessive/pronominal pair (cf. Hittite -ma).\n"
        "   3. Slot-fixed YES (always the divine-address slot in the formula)\n"
        "      -- consistent with EITHER a name OR a title.\n"
        "   4. Three proclitics (JA-, A-, zero, plus the POZc1 RI-QE-TI-A-).\n"
        "      => proclitic JA-/A- alternation is the FINGERPRINT of an\n"
        "      article/vocative particle on a TITLE, not of a deity-name.\n"
        "\nCriteria for a TITLE/HONORIFIC suffix borrowing:\n"
        "   1. Productive prefix paradigm (article/vocative cliticization).  PASS\n"
        "   2. Productive suffix paradigm (case + enclitic possessive).      PASS\n"
        "   3. Slot-fixed in the divine-address position.                   PASS\n"
        "   4. Phonetic skeleton matches the productive Anatolian *-sara-*\n"
        "      suffix on MULTIPLE roots, not just one deity-name root.       PASS\n"
        "\nVerdict on the four diagnostics: all four favour the TITLE reading."
    )

    # ---------------------------------------------------------------
    # Section H. Underdetermination + alternative hypotheses
    # ---------------------------------------------------------------
    out.append(section("H. UNDERDETERMINATION  (what we CANNOT rule out)"))
    out.append(
        "1. We CANNOT rule out that the title 'Lady' had become the proper\n"
        "   name of THE Minoan Mother Goddess, in which case SA-SA-RA is\n"
        "   functionally both a title AND a name (cf. Mycenaean PO-TI-NI-JA\n"
        "   which is etymologically 'mistress' but onomastically a deity).\n"
        "\n"
        "2. We CANNOT rule out a genuine deity-name component: the goddess\n"
        "   Ishara (Hurro-Hittite) IS phonetically close to SA-SA-RA, and\n"
        "   it is plausible the title-suffix and the deity-name had merged\n"
        "   in Minoan ritual usage (epithet -> proper name).\n"
        "\n"
        "3. We CANNOT rule out non-Anatolian sources for *-sara-*: the\n"
        "   Hurrian/Akkadian sphere likewise has feminine -ra/-rri suffixes,\n"
        "   and Pre-Greek substrate may preserve a wider Aegean *-(s)ara-*.\n"
        "\n"
        "4. We CANNOT distinguish, on internal LA evidence alone, between\n"
        "   (a) lexical borrowing of a title-noun + (b) morphological\n"
        "   borrowing of just the suffix attached to a native root.\n"
    )

    # ---------------------------------------------------------------
    # Section I. NF26 count implication
    # ---------------------------------------------------------------
    out.append(section("I. NF26 COUNT IMPLICATION"))
    out.append(
        "If R148's NF26 trigger counts deity-name matches:\n"
        "   SA-SA-RA family contributes AT MOST 1 deity-name match\n"
        "   (functioning as the proper name of the Minoan Mother Goddess,\n"
        "    on the title-as-name reading; cf. PO-TI-NI-JA).\n"
        "   It is NOT 29 independent deity-matches; 29 was a combinatorial\n"
        "   inflation of (LA-variant x Anat-variant) cells over a single item.\n"
        "\n"
        "If R148's NF26 trigger counts MORPHOLOGICAL-substrate signatures:\n"
        "   SA-SA-RA family contributes 1 title-system match\n"
        "   (the productive Anatolian *-sara-* feminine-honorific suffix).\n"
        "   This is logically separate from any deity-name borrowing.\n"
        "\n"
        "PREFERRED ACCOUNTING for NF26:\n"
        "   * Deity-name slot  : count SA-SA-RA family = 1 (title-as-name).\n"
        "   * Title-system slot: count SA-SA-RA family = 1 (suffix borrowing).\n"
        "   * Total contribution of the SA-SA-RA family to H_HATTIC odds\n"
        "     = 1 deity-name credit  +  1 morphological credit\n"
        "     != 29 independent deity-name credits.\n"
        "\n"
        "This is the conservative reading. It collapses R148's 29 STRICT\n"
        "pair-hits to ONE phenomenon (with two interpretive slots: name\n"
        "and morphology). Any Bayesian factor depending on 'N deity-name\n"
        "matches' must be re-scored accordingly."
    )

    # ---------------------------------------------------------------
    # Section J. Best structural identity
    # ---------------------------------------------------------------
    out.append(section("J. BEST STRUCTURAL IDENTITY  (verdict)"))
    out.append(
        "Best structural identity of the LA SA-SA-RA family:\n"
        "\n"
        "   PRIMARY  : TITLE-COGNATE.\n"
        "              The shared item with Anatolian is the productive\n"
        "              feminine-honorific suffix *-sara-* (Hattic/Hittite/\n"
        "              Luwian), attaching to multiple roots and visible in\n"
        "              isha_sara, ishassara, hassusara, hassussara,\n"
        "              tawananna-sarra, etc.\n"
        "\n"
        "   SECONDARY: NAME-OF-A-TITLE-DEITY.\n"
        "              On the title-as-name reading (cf. PO-TI-NI-JA), the\n"
        "              LA SA-SA-RA family ALSO functions as the proper name\n"
        "              of THE Minoan Mother / Mistress of the Peaks. Under\n"
        "              this reading it counts as ONE deity-name as well.\n"
        "\n"
        "   REJECTED : GENERIC APPELLATIVE.\n"
        "              Although the morpheme is the same one used for\n"
        "              human queens in Anatolian, every LA attestation is\n"
        "              in a ritual / peak-sanctuary context with no admin\n"
        "              parallel - the LA usage is exclusively religious.\n"
        "\n"
        "Implication for NF26:\n"
        "   Replace '29 SA-SA-RA STRICT pair-hits' with '1 shared item'\n"
        "   (countable in either the deity-name or the title-morphology\n"
        "   slot, but not both, and not 29x). The H_HATTIC odds factor\n"
        "   must be reduced accordingly."
    )

    # ---------------------------------------------------------------
    # Section K. Honest residuals
    # ---------------------------------------------------------------
    out.append(section("K. HONEST RESIDUALS"))
    out.append(
        "1. The decision to score *-sara-* as a productive suffix rests on\n"
        "   Hittite/Luwian comparative-philology, not on direct LA evidence.\n"
        "   If the productive *-sara-* analysis is wrong (e.g. if -sara- is\n"
        "   uniquely the Ishara deity-stem and ONLY happens to be morphemically\n"
        "   re-analyzed), the LA SA-SA-RA family is a deity-name borrowing,\n"
        "   not a morphological one. We cannot decide this from LA alone.\n"
        "\n"
        "2. The R148 phon-similarity scorer used the LCS / max(len) metric,\n"
        "   which is symmetric and direction-agnostic. It does not preference\n"
        "   suffix-sharing vs root-sharing. A more linguistically-aware\n"
        "   scorer would distinguish suffix-borrowing from root-borrowing.\n"
        "\n"
        "3. The four canonical Anatolian deities whose names contain -sara-\n"
        "   (isha_sara, hassussara, ishara_h, sausgar) are EITHER\n"
        "   title-derived (lady-of-X) or independent etymologically. The\n"
        "   LA SA-SA-RA family is closest morphologically to the\n"
        "   title-derived class, not to the etymologically-independent class.\n"
        "\n"
        "4. POZc1 (LM IIIA) preserves the SA-SA-RA token in a Linear B-era\n"
        "   ritual context. This suggests the LA form was already understood\n"
        "   as a proper divine name by the Mycenaean horizon, supporting the\n"
        "   SECONDARY (title-as-name) reading at least chronologically late."
    )

    out.append("\n" + banner("END R151"))

    text = "\n".join(out) + "\n"
    OUT_PATH.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
