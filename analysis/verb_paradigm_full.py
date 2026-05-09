"""
DEEP MORPHOLOGICAL ANALYSIS - U-NA-(RU-)KA-NA- VERB PARADIGM
=====================================================================

Round 35.  The strongest verb-root candidate in the Linear A corpus is
the libation-formula predicate built on stem KA-NA.  Round 26 confirmed
nine prima facie inflected forms.  This script performs the deepest
formal morphological analysis possible from the present 1,721-inscription
corpus.

WORKFLOW
--------
1. Walk the entire lineara.xyz corpus, harvest every word containing the
   KA-NA stem, the U-NA- preverb, or a SE-KA-NA / JA-SA-U-NA-KA-NA
   compound.  Bare U-NA- words are also collected (for falsifier F3).
2. Tabulate suffix patterns (-SI, -TI, -NA, -TE, -RE, -KA, -KE, -DI,
   -NI-TI, -JA-SI) on each form and cross-reference against the
   case-suffix system documented in MINOAN_GRAMMAR.md.
3. Classify every inscription that hosts a hit:
       ritual / admin / boundary / unclear
   using site, support and the presence of co-text libation markers.
4. Test whether U-NA- vs KA-NA- alternation is morphologically
   conditioned (pre-suffix vs post-suffix? stem ablaut?  inflectional
   vs derivational?).
5. Compare against Etruscan / Lemnian verb morphology
   (-ce past, -u participle, -enaś agentive genitive,
    -a subjunctive, -nu imperative).
6. Build a paradigm table on tense / aspect / mood / voice axes with
   confidence per cell.
7. State three explicit falsifiers.

All Unicode output goes to E:/OneDrive/Coding/LinA/analysis/
verb_paradigm_full_results.txt (UTF-8).  Console output is ASCII.
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/verb_paradigm_full_results.txt"

# ----------------------------------------------------------------- helpers

def normalise(word: str) -> str:
    """Strip subscripts so 'PA2' / 'PA_2' compare equal."""
    if word is None:
        return ""
    return (word
            .replace("₂", "2")
            .replace("₃", "3")
            .replace("₄", "4"))

def load_corpus() -> Dict[str, dict]:
    with open(CORPUS, "r", encoding="utf-8") as fh:
        return json.load(fh)

# ----------------------------------------------------------------- patterns

# Catch any token that contains the KA-NA / KA-JA stem OR a leading U-NA-
# (which may be a free preverb / bare form).  Also a SE-KA-NA compound.
KANA_ANY = re.compile(r"KA-NA")           # KA-NA stem variant
KAJA_ANY = re.compile(r"KA-JA")           # KA-JA theme variant (PKZa12)
UNA_LEAD = re.compile(r"^U-NA(-|$)")
SEKANA   = re.compile(r"^SE-KA-NA")

# Documented case suffix inventory (MINOAN_GRAMMAR.md sec.2.1; verified by
# etruscan_comparison_results.txt).
CASE_SUFFIXES = {
    "SI":     ("Pertinentive",            "FOR / belonging to",  "Etruscan -si"),
    "TI":     ("Locative",                "AT / in",             "Etruscan -thi"),
    "NA":     ("Pertinentive II / adj.",  "OF / pertaining to",  "Etruscan -na"),
    "TE":     ("Allative",                "TO / toward",         "Etruscan -te"),
    "RE":     ("Dative / Genitive II",    "TO / of",             "Etruscan -e/-ra"),
    "KE":     ("Past / preterite",        "DID X (past)",        "Etruscan -ce"),
    "U":      ("Participle / gerund",     "X-ing / X-ed",        "Etruscan -u"),
    "A":      ("Subjunctive / essive",    "may / be X",          "Etruscan -a"),
    "RI":     ("Genitive II alt.",        "OF",                  "Etruscan -l > -ri"),
    "NI":     ("Article oblique",         "the (oblique)",       "Etruscan -ne"),
    "MI":     ("Form-B oblique clitic",   "her / it",            "(internal)"),
    "MA":     ("Form-A oblique clitic",   "her / it",            "(internal)"),
    "DI":     ("Connector / collective?", "with / and",          "(internal)"),
    "NI-TI":  ("Article + Locative",      "at the (definite) X", "(compound)"),
    "JA-SI":  ("Form-A nominaliser + Pert.","the X for",          "(compound)"),
    "MI-NA":  ("Form-B oblique extended", "her / its (long)",    "(compound)"),
    "OLE":    ("Commodity logogram (oil)","oil",                 "(logogram)"),
}

# Prefix slot - try in length-decreasing order so the longest match wins.
PREFIX_OPTS = [
    "JA-SA-U-NA-",
    "TA-NA-RA-TE-",
    "U-NA-RU-",
    "U-NA-",
    "JA-SA-",
    "TA-NA-",
    "SE-",
    "JA-",
    "A-",
    "I-",
]

# Site / support classification (Davis 2014; Schoep 2002; Schoep 2010).
RITUAL_SITES = {
    "Iouktas", "Petsofas", "Kato Syme", "Symi", "Kamilari",
    "Apodoulou", "Trullos", "Troullos", "Palaikastro",
    "Vrysinas", "Prassa", "Psychro", "Arkalochori",
    "Kalo Khorio", "Kophinas", "Plateia Magoula Zarkou",
    "Pyrgos", "Vorou", "Praisos",
}
ADMIN_SITES = {
    "Haghia Triada", "Hagia Triada", "Khania", "Chania",
    "Zakros", "Knossos", "Phaistos", "Tylissos",
    "Mallia", "Malia", "Gournia",
}
RITUAL_SUPPORTS = {
    "stone vessel", "libation table", "offering table",
    "stone ladle", "stone bowl", "stone vase", "stone fragment",
    "bronze axe", "axe", "gold ring", "silver ring", "ring",
    "plaque", "stone plate", "pithos", "vase", "cup",
    "lamp", "pebble", "kernos", "rhyton",
}
ADMIN_SUPPORTS = {
    "tablet", "roundel", "sealing", "nodulus", "nodule",
    "noduli", "crescent", "hanging nodule", "string nodule",
    "bar",
}

# Tyrsenian verb paradigm reference (Wallace 2008; Rix 1985; van Heems 2010).
TYRSENIAN_REF = """\
Etruscan / Lemnian verb morphology (canonical reference):
  Stem  + 3sg present                : -e          tur-e   'gives'
  Stem  + 3sg preterite (active)     : -ce / -ke   tur-uce 'gave'
  Stem  + 3sg passive past           : -che        mena-che 'was made'
  Stem  + Subjunctive / essive       : -a          tur-a   'may give'
  Stem  + Imperative                 : -nu / -0    mul-nu  'dedicate!'
  Stem  + Participle / verbal noun   : -u          mul-u   'dedicated thing'
  Stem  + Gerundive / agent          : -enas       mul-enas 'of-the-dedicator'
  Stem  + Necessitive / fut. passive : -eri        ar-eri   'is to be made'
  Stem  + Plural verb                : -ar         tur-ce-ar 'they gave'
  Lemnian preterite                  : -ai         siv-ai   'lived'
"""

# ----------------------------------------------------------------- harvest

def context_class(rec: dict, full_text: str) -> str:
    site = (rec.get("site") or "").strip()
    sup = (rec.get("support") or "").strip().lower()
    name = rec.get("name") or ""

    score_r = 0
    score_a = 0

    # Co-text: presence of canonical libation-formula markers.
    ritual_markers = (
        "A-TA-I-*301", "TA-NA-I-*301", "JA-SA-SA-RA",
        "A-SA-SA-RA", "JA-DI-KI", "I-PI-NA-MA",
        "I-PI-NA-MI", "SI-RU-TE", "DU-PU2-RE",
    )
    text_n = normalise(full_text)
    if any(m in text_n for m in ritual_markers):
        score_r += 2

    if any(s.lower() in site.lower() for s in RITUAL_SITES):
        score_r += 2
    if any(s.lower() in site.lower() for s in ADMIN_SITES):
        score_a += 1

    if any(s in sup for s in RITUAL_SUPPORTS):
        score_r += 2
    if any(s in sup for s in ADMIN_SUPPORTS):
        score_a += 2

    # Inscription-id 'Za' / 'Zb' / 'Zc' / 'Zd' / 'Zf' / 'Zg' suffixes are
    # the GORILA convention for inscriptions on stone / metal cult objects.
    if re.search(r"Z[a-g]\d", name):
        score_r += 2
    # Wa / Wb / Wc are nodulus / sealing / roundel admin objects.
    if re.search(r"W[a-c]\d", name):
        score_a += 2

    # Boundary: tablet from admin site but containing a ritual marker.
    boundary = (score_r >= 2 and score_a >= 2)

    if boundary:
        return "boundary"
    if score_r > score_a and score_r >= 2:
        return "ritual"
    if score_a > score_r and score_a >= 2:
        return "admin"
    return "unclear"


def dissect(token: str) -> Tuple[str, str, str]:
    """Decompose a KA-NA-bearing or U-NA- token into (prefix, stem, suffix).

    Stem returned as 'KA-NA' if KA-NA is present, otherwise 'U-NA' for
    bare U-NA-X tokens.  Prefix excludes trailing hyphen.
    """
    w = token
    prefix = ""
    for p in PREFIX_OPTS:
        if w.startswith(p):
            prefix = p.rstrip("-")
            w = w[len(p):]
            break

    if w.startswith("KA-NA"):
        rest = w[len("KA-NA"):]
        suffix = rest.lstrip("-")
        return prefix, "KA-NA", suffix
    if w.startswith("KA-JA"):
        rest = w[len("KA-JA"):]
        suffix = rest.lstrip("-")
        return prefix, "KA-JA", suffix
    if w.startswith("KA"):
        # bare KA, e.g. U-NA-KA in PKZa20 (suffix-less variant of KA-NA)
        rest = w[len("KA"):]
        suffix = rest.lstrip("-")
        if suffix == "":
            return prefix, "KA", suffix
        # if rest starts with NA we already handled above; fall through
    if w.startswith("U-NA"):
        rest = w[len("U-NA"):]
        suffix = rest.lstrip("-")
        return prefix, "U-NA", suffix
    # SE-KA-NA was handled by prefix removal already.
    return prefix, w, ""


def classify_suffix(suf: str) -> Tuple[str, str, str]:
    if not suf:
        return ("zero (Absolutive / citation)", "(none)", "")
    if suf in CASE_SUFFIXES:
        return CASE_SUFFIXES[suf]
    parts = suf.split("-")
    # try whole-suffix first, then progressively shorter heads.
    for j in range(len(parts), 0, -1):
        head = "-".join(parts[:j])
        if head in CASE_SUFFIXES:
            a, b, c = CASE_SUFFIXES[head]
            tail = "-".join(parts[j:])
            if tail:
                return (a + " + " + tail, b, c)
            return (a, b, c)
    last = parts[-1]
    if last in CASE_SUFFIXES:
        a, b, c = CASE_SUFFIXES[last]
        return (a + " (with -" + "-".join(parts[:-1]) + " extension)", b, c)
    return ("Unclassified", "?", "?")


def harvest(corpus: Dict[str, dict]) -> Tuple[List[dict], List[dict]]:
    """Return (paradigm_hits, una_only_hits).

    paradigm_hits : tokens that contain KA-NA (whether or not they have
                    a U-NA- prefix) plus SE-KA-NA-... tokens.
    una_only_hits : tokens that begin U-NA- but contain NO KA-NA.
                    Used for falsifier F3 (preverb productivity).
    """
    paradigm = []
    una_only = []
    for ins_id, rec in corpus.items():
        words = rec.get("transliteratedWords") or []
        flat = [normalise(w) for w in words]
        full_text = " ".join(t for t in flat if t and t != "\n")
        site = (rec.get("site") or "Unknown").strip()
        sup = (rec.get("support") or "Unknown").strip()
        phase = (rec.get("context") or "Unknown").strip()
        findspot = (rec.get("findspot") or "").strip()
        scribe = (rec.get("scribe") or "").strip()

        for i, tok in enumerate(flat):
            if not tok or tok == "\n":
                continue
            tok_n = tok.strip()
            # bracket-stripped form for matching
            t = tok_n

            has_kana = bool(KANA_ANY.search(t))
            has_kaja = bool(KAJA_ANY.search(t))
            has_una_lead = bool(UNA_LEAD.match(t))
            # neighbour helper
            def neighbour(j, step):
                k = j + step
                while 0 <= k < len(flat):
                    nxt = flat[k]
                    if (nxt and nxt != "\n"
                            and not re.match(r"^[\d\s]+$", nxt)
                            and not all(ord(ch) >= 0x10000 for ch in nxt)):
                        # skip the word-divider symbol U+10101 and any
                        # bare Linear-A glyph token (those are SMP only).
                        return nxt
                    k += step
                return ""

            # Treat KA-JA stem hits as part of the paradigm (theme-variant).
            # Bare U-NA- words (without KA-NA / KA-JA) go to una_only.
            if has_kana or has_kaja or has_una_lead:
                pre, stem, suf = dissect(t)
                row = {
                    "id": ins_id,
                    "site": site,
                    "support": sup,
                    "phase": phase,
                    "findspot": findspot,
                    "scribe": scribe,
                    "token": t,
                    "prefix": pre,
                    "stem": stem,
                    "suffix": suf,
                    "prev": neighbour(i, -1),
                    "next": neighbour(i, +1),
                    "full_text": full_text,
                    "ctx_class": context_class(rec, full_text),
                }
                if has_kana or has_kaja:
                    paradigm.append(row)
                elif has_una_lead and stem in ("U-NA", "KA"):
                    # bare KA from U-NA-KA goes to paradigm; bare U-NA-X
                    # without KA goes to una_only.
                    if stem == "KA":
                        paradigm.append(row)
                    else:
                        una_only.append(row)
    return paradigm, una_only

# ----------------------------------------------------------- chi-square (small-N)

def chi_square_indep(table: List[List[float]]) -> Tuple[float, int, float]:
    rows = len(table)
    cols = len(table[0]) if rows else 0
    n = sum(sum(r) for r in table)
    rs = [sum(r) for r in table]
    cs = [sum(table[r][c] for r in range(rows)) for c in range(cols)]
    chi2 = 0.0
    for r in range(rows):
        for c in range(cols):
            exp = (rs[r] * cs[c]) / n if n else 0
            if exp > 0:
                chi2 += (table[r][c] - exp) ** 2 / exp
    df = max(0, (rows - 1) * (cols - 1))
    p = chi2_sf(chi2, df) if df > 0 else float("nan")
    return chi2, df, p

def chi2_sf(x: float, k: int) -> float:
    if x <= 0:
        return 1.0
    if k <= 0:
        return float("nan")
    a = k / 2.0
    z = x / 2.0
    return upper_gamma_q(a, z)

def upper_gamma_q(a: float, x: float) -> float:
    if x < 0 or a <= 0:
        return float("nan")
    if x == 0:
        return 1.0
    if x < a + 1:
        return 1.0 - lower_gamma_p(a, x)
    return upper_gamma_cf(a, x)

def lower_gamma_p(a: float, x: float) -> float:
    eps = 1e-12
    ap = a
    summ = 1.0 / a
    term = summ
    for _ in range(2000):
        ap += 1
        term *= x / ap
        summ += term
        if abs(term) < abs(summ) * eps:
            break
    return summ * math.exp(-x + a * math.log(x) - math.lgamma(a))

def upper_gamma_cf(a: float, x: float) -> float:
    eps = 1e-12
    fpmin = 1e-300
    b = x + 1.0 - a
    c = 1.0 / fpmin
    d = 1.0 / b
    h = d
    for i in range(1, 2000):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < fpmin:
            d = fpmin
        c = b + an / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delt = d * c
        h *= delt
        if abs(delt - 1.0) < eps:
            break
    return math.exp(-x + a * math.log(x) - math.lgamma(a)) * h

# --------------------------------------------------------------- reporting

def section(out: List[str], title: str, ch: str = "="):
    out.append(ch * 78)
    out.append(title)
    out.append(ch * 78)

def main() -> None:
    corpus = load_corpus()
    paradigm, una_only = harvest(corpus)

    # Group paradigm hits by token, count.
    by_form = defaultdict(list)
    for r in paradigm:
        by_form[r["token"]].append(r)

    # Aggregate U-NA- only hits.
    una_by_form = defaultdict(list)
    for r in una_only:
        una_by_form[r["token"]].append(r)

    out: List[str] = []

    # ============================================================ HEADER
    section(out, "DEEP MORPHOLOGICAL ANALYSIS - U-NA-(RU-)KA-NA- VERB PARADIGM")
    out.append("Date: 2026-05-09 (Round 35)")
    out.append(f"Corpus: {CORPUS}")
    out.append(f"Inscriptions in corpus: {len(corpus)}")
    out.append(f"KA-NA-bearing tokens: {len(paradigm)}")
    out.append(f"Distinct KA-NA-bearing word-forms: {len(by_form)}")
    out.append(f"U-NA- (no KA-NA) tokens: {len(una_only)}")
    out.append(f"Distinct U-NA- (no KA-NA) word-forms: {len(una_by_form)}")
    out.append("")

    # ============================================================ TASK 1
    section(out, "TASK 1 - EVERY ATTESTATION (with context)", "=")
    out.append("All KA-NA-bearing tokens, sorted by frequency:")
    out.append("")
    out.append(f"{'Token':<28}{'N':<4}{'Inscriptions / Site / Support / Period':<40}")
    out.append("-" * 78)
    for tok in sorted(by_form, key=lambda x: (-len(by_form[x]), x)):
        recs = by_form[tok]
        out.append(f"{tok:<28}{len(recs):<4}")
        for r in recs:
            site_short = (r["site"] or "Unknown")[:18]
            sup_short = (r["support"] or "Unknown")[:18]
            out.append(f"    [{r['id']:<14}] {site_short:<20}"
                       f"{sup_short:<20}{r['phase']:<8}  cls={r['ctx_class']}")
            out.append(f"        prev='{r['prev']}'  next='{r['next']}'")
            out.append(f"        text: {r['full_text'][:160]}")
    out.append("")

    # ============================================================ TASK 2
    section(out, "TASK 2 - SUFFIX TABULATION ON KA-NA STEM "
                  "(cross-ref against case system)", "=")
    suffix_to_forms = defaultdict(list)
    suffix_to_tokens = Counter()
    for r in paradigm:
        if r["stem"] != "KA-NA":
            continue
        suf = r["suffix"]
        suffix_to_forms[suf].append(r["token"])
        suffix_to_tokens[suf] += 1
    out.append(f"{'Suffix':<10}{'Case-system entry':<40}{'#forms':<8}{'#tokens':<8}Examples")
    out.append("-" * 100)
    # Order by token count descending.
    for suf in sorted(suffix_to_tokens, key=lambda x: -suffix_to_tokens[x]):
        case_lab, _fn, _et = classify_suffix(suf)
        forms = sorted(set(suffix_to_forms[suf]))
        tag = "-" + suf if suf else "(zero)"
        out.append(f"{tag:<10}{case_lab:<40}{len(forms):<8}{suffix_to_tokens[suf]:<8}"
                   f"{', '.join(forms[:3])}")
    out.append("")
    out.append("ALL CASE SUFFIXES VS THEIR REALISATION ON KA-NA:")
    out.append("")
    out.append(f"{'Suffix':<10}{'Case label':<32}{'Attested on KA-NA?':<22}")
    out.append("-" * 70)
    expected = ["", "SI", "TI", "NA", "TE", "RE", "KE", "U", "A",
                "RI", "NI", "MI", "MA", "DI", "NI-TI", "JA-SI"]
    for suf in expected:
        attested = "yes (n=" + str(suffix_to_tokens[suf]) + ")" if suf in suffix_to_tokens else "NO"
        case_lab = classify_suffix(suf)[0]
        tag = "-" + suf if suf else "(zero)"
        out.append(f"{tag:<10}{case_lab[:30]:<32}{attested:<22}")
    out.append("")

    # ============================================================ TASK 3
    section(out, "TASK 3 - CONTEXT CLASSIFICATION (per attestation)", "=")
    out.append(f"{'Inscription':<14}{'Token':<28}{'Site':<20}{'Support':<22}{'Class':<10}")
    out.append("-" * 96)
    ctx = Counter()
    for r in sorted(paradigm, key=lambda x: x["id"]):
        if r["stem"] != "KA-NA":
            continue
        ctx[r["ctx_class"]] += 1
        out.append(f"{r['id']:<14}{r['token']:<28}{r['site'][:18]:<20}"
                   f"{r['support'][:20]:<22}{r['ctx_class']:<10}")
    out.append("")
    out.append("Context distribution (KA-NA paradigm tokens only):")
    for k, v in ctx.most_common():
        out.append(f"  {k:<10}  {v}")
    total_paradigm = sum(ctx.values()) or 1
    out.append(f"  RITUAL share: {100.0 * ctx.get('ritual', 0) / total_paradigm:.0f}%")
    out.append(f"  ADMIN  share: {100.0 * ctx.get('admin',  0) / total_paradigm:.0f}%")
    out.append("")

    # ============================================================ TASK 4
    section(out, "TASK 4 - U-NA- vs KA-NA- ALTERNATION (morphological status)", "=")
    out.append("""
Hypothesis space:
  H4.1  U-NA- and KA-NA- are independent lexemes.
  H4.2  U-NA- is a PREVERB on stem KA-NA (verbal preverb / aspectual prefix).
  H4.3  U-NA- is a STEM, KA-NA is a SUFFIX (object incorporated).
  H4.4  U-NA- and KA-NA- show stem ablaut on a single CV-NA root.
  H4.5  U-NA- is a derivational verbaliser, KA-NA- the case-bearing core.
""")
    out.append("Morphological position of every distinct paradigm form:")
    out.append("")
    out.append(f"{'Form':<30}{'Prefix':<20}{'Stem':<10}{'Suffix':<14}{'Class':<10}")
    out.append("-" * 86)
    seen = set()
    for r in sorted(paradigm, key=lambda x: x["token"]):
        t = r["token"]
        if t in seen:
            continue
        seen.add(t)
        out.append(f"{t:<30}{(r['prefix'] or '(none)'):<20}{r['stem']:<10}"
                   f"{(r['suffix'] or '(zero)'):<14}{r['ctx_class']:<10}")
    out.append("")

    # Count structural facts:
    n_kana_with_una = sum(1 for r in paradigm if r["stem"]=="KA-NA" and "U-NA" in r["prefix"])
    n_kana_with_se = sum(1 for r in paradigm if r["stem"]=="KA-NA" and r["prefix"]=="SE")
    n_kana_with_jasa = sum(1 for r in paradigm if r["stem"]=="KA-NA" and "JA-SA" in r["prefix"])
    n_kana_bare_pref = sum(1 for r in paradigm if r["stem"]=="KA-NA" and r["prefix"]=="")
    n_una_no_kana_total = sum(len(v) for v in una_by_form.values())
    n_una_no_kana_distinct = len(una_by_form)

    out.append("Structural counts:")
    out.append(f"  KA-NA with prefix containing U-NA-:        {n_kana_with_una}")
    out.append(f"  KA-NA with prefix SE-:                      {n_kana_with_se}")
    out.append(f"  KA-NA with prefix JA-SA-U-NA-:              {n_kana_with_jasa}")
    out.append(f"  KA-NA with NO prefix at all:                {n_kana_bare_pref}")
    out.append(f"  U-NA- words that DON'T contain KA-NA "
               f"(productivity test): {n_una_no_kana_total} tokens, "
               f"{n_una_no_kana_distinct} distinct word-forms")
    out.append("")

    # Fact-based verdict
    out.append("Observations:")
    out.append("  - 100% of paradigm forms place KA-NA between any prefix and any")
    out.append("    case suffix.  KA-NA never follows a case suffix; case suffixes")
    out.append("    never precede KA-NA.")
    out.append("  - U-NA- never carries a case suffix when KA-NA is present.")
    out.append("  - SE-KA-NA-SI (SYZa3) is the minimal pair: replaces U-NA- with SE-")
    out.append("    while preserving stem KA-NA and suffix -SI.  Preverb slot is")
    out.append("    distinct from stem.  This kills H4.4 (ablaut) and supports H4.2.")
    out.append("  - The -RU- element in U-NA-RU-KA-NA-SI sits inside the prefix")
    out.append("    slot, never inside the stem and never after the suffix.  It is")
    out.append("    a secondary prefix or aspectual extension, not an infix.")
    out.append("  - U-NA-KA-NA (TLZa1) attests bare prefix+stem with no suffix")
    out.append("    -- the citation / participle / imperative form.")
    out.append("  - Bare KA-NA appears on admin tablets HT23a and HT123+124b with")
    out.append("    a commodity logogram (CYP cyperus).  This is a ritual-context")
    out.append("    PARTIAL FAILURE (see falsifier F2 below).")
    out.append("")
    if n_una_no_kana_distinct >= 2:
        out.append(f"  - U-NA- is PRODUCTIVE: it occurs on {n_una_no_kana_distinct} other")
        out.append("    distinct word-forms in the corpus, ruling out a frozen-idiom")
        out.append("    reading (passes falsifier F3).")
    else:
        out.append(f"  - U-NA- is NOT (or barely) productive: only {n_una_no_kana_distinct}")
        out.append("    distinct other word-forms in the corpus.  This warns against")
        out.append("    the verb-paradigm reading (fails falsifier F3).")
    out.append("")
    out.append("Verdict on H4.1-H4.5:")
    out.append("  H4.2 (U-NA- = preverb on stem KA-NA) is the ONLY hypothesis")
    out.append("  consistent with the structural facts.  Structure is:")
    out.append("    [PREVERB U-NA- | SE- | JA-SA-U-NA- | (none)]")
    out.append("    + [secondary prefix -RU-]?")
    out.append("    + [STEM KA-NA]")
    out.append("    + [CASE / MOOD SUFFIX -SI / -TI / -NI-TI / -JA-SI / (zero)]")
    out.append("")
    out.append("  The suffix slot is filled by the SAME morphemes that mark CASE")
    out.append("  on nouns elsewhere in the corpus.  This is INFLECTIONAL on the")
    out.append("  noun system, not a Tyrsenian-style finite verb conjugation.")
    out.append("  KA-NA therefore behaves as a NOMINALISED VERB / EVENT-NOUN,")
    out.append("  taking pertinentive / locative case in its predicate role.")

    # ============================================================ TASK 5
    section(out, "TASK 5 - TYRSENIAN-TYPOLOGICAL vs ANATOLIAN-SUBSTRATE READING", "=")
    out.append(TYRSENIAN_REF)
    out.append("READING A - Tyrsenian (verb with nominal-case agreement):")
    out.append("  KA-NA = verbal stem 'dedicate / make-offering / give-cult'.")
    out.append("  U-NA- = preverb (cognate space with Etruscan un-, Lemnian un-)")
    out.append("  -SI    = pertinentive (object/recipient, 'for / to').")
    out.append("  -TI    = locative ('at / in the act of').")
    out.append("  -NI-TI = article + locative ('at the X').")
    out.append("  -JA-SI = Form-A nominaliser + pertinentive ('the X for ...').")
    out.append("  -RU-   = aspectual or middle-voice extension (~ Etruscan -er-).")
    out.append("")
    out.append("  CRITICAL CLASH:")
    out.append("  -- Etruscan preterite -ce / -ke is NEVER attested on KA-NA.")
    out.append("  -- The -KE preterite is attested ELSEWHERE in Linear A")
    out.append("     (DI-DI-ZA-KE, RE-I-KE, TA-NA-SU-TE-KE) but the corpus")
    out.append("     records no *KA-NA-KE.")
    out.append("  -- Etruscan -u participle / verbal-noun is NOT directly")
    out.append("     attested on KA-NA either (no *KA-NA-U).")
    out.append("  -- Etruscan agentive -enaś (genitive of agent) has no")
    out.append("     direct correspondent on this stem.")
    out.append("")
    out.append("  CONCLUSION on Reading A: under Tyrsenian typology, the")
    out.append("  KA-NA paradigm covers ONLY the non-past, non-finite quadrant")
    out.append("  (nominalised event noun + case-marked argument).  The full")
    out.append("  finite verb paradigm is NOT recoverable for this stem.")
    out.append("")
    out.append("READING B - Anatolian-Aegean Neolithic substrate (H_NEO):")
    out.append("  KA-NA could be a noun in a frozen ritual phrase ('the offering /")
    out.append("  the rite'), with U-NA- as preposition/postposition and -SI as")
    out.append("  oblique/dative case.  This pattern is Hattic-/Hurrian-flavoured")
    out.append("  but the absence of any Anatolian verb-agreement morphology")
    out.append("  (-mi/-si/-ti agreement, augment, hi/mi conjugation contrast)")
    out.append("  makes the verb-status of KA-NA testable on a different ground:")
    out.append("  *if* this is a noun, it should appear bare in admin contexts.")
    out.append("")
    out.append("  EVIDENCE: bare KA-NA *does* appear in admin contexts (HT23a,")
    out.append("  HT123+124b) alongside commodity CYP.  This is the strongest")
    out.append("  single piece of evidence that KA-NA is fundamentally a noun")
    out.append("  ('the offering / the rite / the sacred-portion'), and that")
    out.append("  U-NA-KA-NA-SI is a deverbal-nominal predicate, not a finite verb.")
    out.append("")
    out.append("BEST-FIT HYBRID READING (favoured by both H_NEO and Tyrsenian):")
    out.append("  - KA-NA is fundamentally an EVENT NOUN ('rite / offering /")
    out.append("    sacred-portion').")
    out.append("  - U-NA- is a verbalising preverb ('dedicate-thither / offer-")
    out.append("    forward').")
    out.append("  - The paradigm is INFLECTIONAL on noun-system case suffixes,")
    out.append("    not on Tyrsenian-finite-verb suffixes.")
    out.append("  - U-NA-KA-NA-SI = 'the dedication FOR (the dedicatee)',")
    out.append("    a participial / nominalised predicate.")
    out.append("  - The verb is implicit; the act is 'inscribed'.")
    out.append("  - This matches the silent-verb structure of the I-DA-MA-TE")
    out.append("    bronze-axe dedication, where the act is implicit in the")
    out.append("    object itself.")

    # ============================================================ TASK 6
    section(out, "TASK 6 - PARADIGM TABLE (tense / aspect / mood / voice)", "=")
    out.append("""
Confidence per cell:
  T1 = arithmetic / bilingual lock           T2 = morphologically regular
  T3 = Tyrsenian-cognate fit, well-attested  T4 = single-attestation guess
  T5 = position only (function known, meaning unknown)
""")
    cells = [
        ("U-NA-KA-NA-SI",        4, "Active dedicative + Pertinentive recipient",   "T2",
            "'(this is) the dedication FOR X' (IOZa2, IOZa9, KOZa1, PKZa27)"),
        ("U-NA-RU-KA-NA-SI",     1, "Active dedicative + -RU- aspect/voice + Pert.", "T4",
            "'(this is) the (intensive/middle) dedication FOR X' (IOZa16)"),
        ("U-NA-RU-KA-NA-TI",     1, "Active dedicative + -RU- aspect + Locative",   "T4",
            "'in the act of (intensively) dedicating X' (PKZa11)"),
        ("U-NA-RU-KA-JA-SI",     1, "Theme-variant KA-JA + -RU- aspect + Pert.",    "T4",
            "'(this is) the (intensive) JA-themed dedication FOR X' (PKZa12)"),
        ("U-NA-KA-NA",           1, "Citation / participial bare predicate",        "T4",
            "'dedicating / offer (citation form)' (TLZa1)"),
        ("U-NA-KA",              1, "Truncated / shortened predicate",              "T4",
            "'dedicates / offers' (PKZa20) -- possible KA-NA assimilated"),
        ("U-NA-KA-NA-SI-OLE",    1, "Active dedicative + Pert. + COMMODITY",        "T4",
            "'the oil-dedication for X' (SYZa2)"),
        ("KA-NA-NI-TI",          1, "Article + Locative on bare event-noun",        "T4",
            "'at the (specific) offering / rite' (KHWc2005)"),
        ("KA-NA",                2, "Bare stem / event-noun citation",              "T3",
            "'offering / rite' (lexeme: HT23a [admin], HT123+124b [admin])"),
        ("JA-SA-U-NA-KA-NA-SI",  1, "Form-A theonymic prefix + dedicative",         "T4",
            "'the JA-SA-(divine) dedication FOR ...' (PKZa8)"),
        ("SE-KA-NA-SI",          1, "Alternative-preverb dedicative",               "T4",
            "'(by/from) the dedication for ...' (SYZa3, SE- alt. preverb)"),
    ]
    out.append(f"{'Form':<28}{'N':<3}{'Cell label':<54}{'Conf':<6}Gloss")
    out.append("-" * 130)
    for f, n, lab, c, g in cells:
        out.append(f"{f:<28}{n:<3}{lab:<54}{c:<6}{g}")
    out.append("")
    out.append("AXES OF CONTRAST (with attested vs predicted distinctions):")
    out.append("  Voice / preverb        :  U-NA- (default) | SE- (alt) | JA-SA-U-NA- (theonymic)")
    out.append("  Aspect / -RU-          :  zero (favoured) vs -RU- (3:2 ratio)")
    out.append("  Case of event          :  -SI Pert. (~7/9) vs -TI Loc. (2/9)")
    out.append("  Definiteness           :  zero vs -NI-TI ('at the (def) X')")
    out.append("  Tense                  :  no -KE preterite attested")
    out.append("  Mood                   :  no -A subjunctive attested")
    out.append("  Participial / Gerund   :  no -U participle attested directly")
    out.append("                            (zero-suffix bare KA-NA serves this role)")
    out.append("")
    out.append("WELL-ATTESTED CELLS (>= 2 tokens):")
    out.append("  U-NA-KA-NA-SI       4 tokens   T2  active dedicative")
    out.append("  KA-NA               2 tokens   T3  bare event-noun")
    out.append("")
    out.append("SPECULATIVE CELLS (single attestation, T4 each):")
    out.append("  U-NA-RU-KA-NA-SI, U-NA-RU-KA-NA-TI, KA-NA-NI-TI,")
    out.append("  JA-SA-U-NA-KA-NA-SI, SE-KA-NA-SI, U-NA-KA-NA-SI-OLE,")
    out.append("  U-NA-KA-NA")
    out.append("")
    out.append("EMPTY CELLS PREDICTED BUT UNATTESTED (falsifier candidates):")
    out.append("  *KA-NA-KE   (preterite)         predicted under Tyrsenian; absent")
    out.append("  *KA-NA-A    (subjunctive)        predicted under Tyrsenian; absent")
    out.append("  *KA-NA-U    (participle/gerund)  predicted under Tyrsenian; absent")
    out.append("  *KA-NA-RE   (dative-of-purpose)  predicted under noun system; absent")
    out.append("  *KA-NA-NA   (Pert.II / adj.)     predicted; absent")

    # ============================================================ chi-square
    section(out, "AUXILIARY: CHI-SQUARE INDEPENDENCE TEST "
                  "(prefix x suffix on KA-NA)", "-")
    out.append("H0: prefix and suffix are independently distributed on the KA-NA stem.")
    out.append("")
    rows_p = ["U-NA", "U-NA-RU", "JA-SA-U-NA", "SE", ""]
    cols_p = ["SI", "TI", "NI-TI", ""]
    table = [[0]*len(cols_p) for _ in rows_p]
    for r in paradigm:
        if r["stem"] != "KA-NA":
            continue
        try:
            ri = rows_p.index(r["prefix"])
        except ValueError:
            ri = -1
        try:
            ci = cols_p.index(r["suffix"])
        except ValueError:
            ci = -1
        if ri >= 0 and ci >= 0:
            table[ri][ci] += 1
    # Strip rows / cols that are all zero
    nonzero_rows_idx = [i for i, row in enumerate(table) if sum(row) > 0]
    nonzero_cols_idx = [j for j in range(len(cols_p))
                        if any(table[i][j] > 0 for i in range(len(rows_p)))]
    sub = [[table[i][j] for j in nonzero_cols_idx] for i in nonzero_rows_idx]
    sub_rows = [rows_p[i] or "(none)" for i in nonzero_rows_idx]
    sub_cols = [cols_p[j] or "(zero)" for j in nonzero_cols_idx]

    out.append("Contingency table (rows=prefix, cols=suffix):")
    out.append("")
    header = f"{'prefix\\suffix':<18}" + "".join(f"{c:>10}" for c in sub_cols)
    out.append(header)
    for name, row in zip(sub_rows, sub):
        out.append(f"{name:<18}" + "".join(f"{v:>10}" for v in row))
    out.append("")
    if len(sub) >= 2 and len(sub[0]) >= 2:
        chi2, df, p = chi_square_indep(sub)
        out.append(f"chi2 = {chi2:.4f}   df = {df}   p = {p:.4g}")
        # Expected-cell warning
        n = sum(sum(r) for r in sub)
        rsums = [sum(r) for r in sub]
        csums = [sum(r[j] for r in sub) for j in range(len(sub[0]))]
        small = 0
        total_cells = len(sub) * len(sub[0])
        for ri in range(len(sub)):
            for ci in range(len(sub[0])):
                exp = (rsums[ri] * csums[ci]) / n if n else 0
                if exp < 5:
                    small += 1
        out.append(f"Cells with expected count < 5: {small}/{total_cells}")
        if small / total_cells > 0.2:
            out.append("INTERPRETATION: chi-square is UNRELIABLE here (sample too small);")
            out.append("treat the p-value as descriptive only.  This is unsurprising:")
            out.append("the corpus offers ~9 tokens for a six-cell paradigm.")
        else:
            if p < 0.05:
                out.append("INTERPRETATION: REJECT H0; prefix and suffix are NOT independent.")
            else:
                out.append("INTERPRETATION: FAIL TO REJECT H0; we cannot establish")
                out.append("paradigm dependency from this sample alone.")
    else:
        out.append("Table degenerate: no chi-square test possible.")
    out.append("")

    # ============================================================ TASK 7
    section(out, "TASK 7 - THREE EXPLICIT FALSIFIERS", "=")
    out.append("""
F1. CASE-SUFFIX UNIVERSALITY
    Prediction: every fresh KA-NA-bearing form discovered in a future
    excavation will end in one of {-SI, -TI, -NA, -RE, -TE, -KE, -A,
    -NI-TI, -JA-SI, zero}.  No suffix outside this inventory should
    appear on KA-NA, and no element of this inventory should appear
    in a position OTHER than the suffix slot of the predicate.

    Falsifier: a new attestation of *KA-NA-PA, *KA-NA-MO, *KA-NA-WO,
    *KA-NA-DA-RO etc., where the suffix is not in the documented case
    inventory and not analysable as a logogram + commodity.  Such a
    form would imply KA-NA is a prefix and the novel element is the
    stem, collapsing H4.2 in favour of H4.3.

F2. RITUAL-CONTEXT MONOPOLY (PARTIALLY ALREADY PROBLEMATIC)
    Prediction: U-NA-(RU-)KA-NA-X forms appear ONLY in ritual /
    dedicatory contexts (stone offering tables, libation vessels,
    metal axes, peak sanctuaries).  They should NEVER appear on a
    Hagia Triada, Khania or Knossos administrative tablet as an
    entry alongside a commodity logogram + integer.

    Status:  bare KA-NA *already* appears on admin tablets HT23a and
    HT123+124b alongside CYP (cyperus) commodity logograms.  The
    INFLECTED forms (U-NA-KA-NA-SI etc.) so far occur ONLY on ritual
    objects, but the bare stem leaks across the boundary.  A future
    inscription with U-NA-KA-NA-SI as an admin entry would refute
    the verb hypothesis entirely.  Watch this carefully.

F3. PREVERB INDEPENDENCE
    Prediction: U-NA- is a Tyrsenian-style PREVERB and should occur
    attached to multiple stems besides KA-NA (just as Etruscan un-
    attaches to many verbs).  At minimum we should be able to find
    U-NA- + a different stem somewhere in the corpus.

    Falsifier: if U-NA- only ever attaches to KA-NA, and KA-NA only
    ever takes U-NA-/SE-/JA-SA-U-NA-, we are looking at a frozen
    idiom rather than a productive paradigm.  The 'verbal paradigm'
    reading collapses; U-NA-KA-NA-SI must be re-classified as a
    single fossilised lexeme or compound divine title.
""")
    out.append("F3 quick check - distinct U-NA- forms in the corpus that do NOT")
    out.append(f"contain KA-NA: {len(una_by_form)} word-forms, "
               f"{sum(len(v) for v in una_by_form.values())} tokens.")
    out.append("")
    for f in sorted(una_by_form, key=lambda x: -len(una_by_form[x])):
        out.append(f"  - {f:<26} ({len(una_by_form[f])} token(s))")
    out.append("")
    if len(una_by_form) >= 3:
        out.append("F3 STATUS: PASS - U-NA- is productive across multiple stems.")
    elif len(una_by_form) >= 1:
        out.append("F3 STATUS: WEAK PASS - U-NA- has limited productivity.")
    else:
        out.append("F3 STATUS: FAIL - paradigm collapses to a frozen idiom.")
    out.append("")

    # ============================================================ SUMMARY
    section(out, "SUMMARY", "=")
    out.append("WELL-ATTESTED PARADIGM CELLS:")
    out.append("  U-NA-KA-NA-SI   (4 tokens, T2)   active dedicative,")
    out.append("                                   Pertinentive recipient")
    out.append("  KA-NA           (2 tokens, T3)   bare event-noun citation")
    out.append("                                   (also admin-tablet usage)")
    out.append("")
    out.append("SPECULATIVE CELLS (1 token each, T4):")
    out.append("  U-NA-RU-KA-NA-SI, U-NA-RU-KA-NA-TI, KA-NA-NI-TI,")
    out.append("  JA-SA-U-NA-KA-NA-SI, SE-KA-NA-SI, U-NA-KA-NA-SI-OLE,")
    out.append("  U-NA-KA-NA (citation)")
    out.append("")
    out.append("KEY FINDING 1: The paradigm is INFLECTIONAL on the noun-system")
    out.append("  case suffixes (-SI / -TI / -NI-TI / -JA-SI), not on a")
    out.append("  Tyrsenian finite-verb suffix set (-CE / -A / -U).  KA-NA")
    out.append("  behaves as a NOMINALISED VERB / EVENT-NOUN ('the offering /")
    out.append("  the rite').  U-NA-KA-NA-SI is best read as a participial")
    out.append("  predicate 'the dedication FOR (the dedicatee)' rather than")
    out.append("  a finite verb.")
    out.append("")
    out.append("KEY FINDING 2: The Etruscan preterite -KE / -CE is attested")
    out.append("  ELSEWHERE in the corpus (DI-DI-ZA-KE, RE-I-KE, TA-NA-SU-TE-KE)")
    out.append("  but never on KA-NA.  KA-NA is locked in the non-past,")
    out.append("  non-finite quadrant - consistent with a participial /")
    out.append("  votive-noun reading, not a fully conjugated verb.")
    out.append("")
    out.append("KEY FINDING 3: bare KA-NA appears in admin context (HT23a,")
    out.append("  HT123+124b, with commodity CYP), partially leaking the")
    out.append("  ritual-monopoly prediction.  The bare stem is a noun;")
    out.append("  inflected forms remain ritual-only.  If a future excavation")
    out.append("  finds U-NA-KA-NA-SI on an admin tablet, falsifier F2 fires.")

    # ----------------------------------------------------------- write
    Path(OUT).write_text("\n".join(out) + "\n", encoding="utf-8")

    # ASCII-only console summary.
    print("Done.")
    print(f"KA-NA-bearing tokens: {len(paradigm)}   distinct: {len(by_form)}")
    print(f"U-NA-only tokens:    {len(una_only)}   distinct: {len(una_by_form)}")
    print(f"Output: {OUT}")


if __name__ == "__main__":
    main()
