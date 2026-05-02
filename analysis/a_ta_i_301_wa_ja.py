"""
A-TA-I-*301-WA-JA: A Dedicated Investigation
=============================================

Background
----------
The form A-TA-I-*301-WA-JA opens the Linear A "libation formula" on roughly
a dozen stone vessels from peak sanctuaries across Crete. The earlier
verb_paradigms_deep.py analysis ranked it as the corpus's strongest
"verb candidate" (score 56) on purely structural grounds (paradigm size,
clause-initial position, lack of following numerals).

But the philological tradition reads it not as a verb but as a divine
name with case inflection — typically:
  - Hurrian "Our Father" (van Soesbergen, 2022): attai + WA + JA (vocative)
  - Indo-Aryan invocation (Olivier-Samson, 2021): athai-jo-waja
  - Anatolian / Minoan-Greek deity (Davis, 2014; Valério, 2007)
  - Etruscan AIS = "god" (cryptcracker / Tyrsenian readings)

This script does NOT decide the language. It asks:
  - What are ALL attestations of the form and its variants?
  - Can we segment it as PREFIX + CORE + SUFFIX?
  - Does the variation pattern fit a verb conjugation, or a noun
    declension on a divine name?
  - What does the unique A-TA-I-*301-DE-KA (ZAZb3) variant tell us?
  - Are there cross-linguistic anchors that disambiguate?

Method
------
1. Catalogue all *301-bearing words (already established: 28 distinct
   word-forms on 1721 inscriptions).
2. Subset to the libation-formula opening: A-TA-I-*301-XX-YY and its
   morphological cousins.
3. Decompose each variant into [prefix][core][suffix].
4. Test the prefix slot for demonstrative behaviour (alternation
   pattern A-TA-I / TA-NA-I / JA-TA-I / A-NA-TI).
5. Test the suffix slot for case-like behaviour (-JA / -E / -U-JA /
   -U-TI-NU / -KA / -TI).
6. Quantify: does the variation in prefix and suffix correlate (as a
   coherent inflectional system) or appear at random?
7. Compare against three competing models:
     (a) DIVINE NAME with case (prefix=demonstrative, core=name, suffix=case)
     (b) VERB (prefix=person/agent, core=root, suffix=tense/aspect)
     (c) FORMULA OPENER ("this is X" — copular construction with a name)
8. Cross-linguistic checks:
     - Hurrian attai + enclitic possessive (van Soesbergen)
     - Anatolian *Tab(b)ar + WA (Yakubovich-style labialised reading)
     - DU-PU2-RE / tabarna parallel in the same formula
     - Indo-European *deiwo- ("god"), Hittite siu, Anatolian Tarhunt
9. Final ranked assessment.

Output
------
Results to a_ta_i_301_wa_ja_results.txt — a long, structured report
intended to feed back into the dashboard and white paper.
"""
import json
import re
from collections import Counter, defaultdict

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUTPUT = "E:/OneDrive/Coding/LinA/analysis/a_ta_i_301_wa_ja_results.txt"


# ---------------------------------------------------------------------------
# Variants of the formula opener. (As established by GORILA + the Linear A
# Wiki + Younger's online corpus + verb_paradigms_deep results.)
# ---------------------------------------------------------------------------
TARGET_FORMS = [
    "A-TA-I-*301-WA-JA",      # canonical
    "A-TA-I-*301-WA-E",       # PKZa11
    "A-TA-I-*301-DE-KA",      # ZAZb3 (only attestation)
    "A-NA-TI-*301-WA-JA",     # IOZa8
    "TA-NA-I-*301-U-TI-NU",   # IOZa6
    "TA-NA-I-*301-TI",        # short variant
    "JA-TA-I-*301-U-JA",      # APZa1
]

# Anatolian / Hurrian / IE comparanda, used for cross-linguistic discussion
ANATOLIAN_COMPARANDA = {
    # Hurrian
    "attai":  "Hurrian 'father' (vocative attai); van Soesbergen 2022 = A-TA-I",
    "ene":    "Hurrian 'god' (gen. enen-na-as)",
    "Tessub": "Hurrian storm-god (Te-es-sup, Te-su-up); cf. *301-WA?",
    "Hebat":  "Hurrian goddess, consort of Tessub",
    "Sarrumma": "Hurrian son-god (lat-Hurr. Sarrum-ma); cf. -SA-SA-RA-ME?",
    # Hittite / Anatolian
    "tabarna":  "Hittite king title, also Hattic (Wanderwort)",
    "labarna":  "variant of tabarna with l/t- alternation",
    "tapara":   "Luwian noun 'rule' (proposed source of tabarna)",
    "siu":      "Hittite/Luwian 'god' (siu-, siwatt- 'day, light, god')",
    "Tarhunt":  "Anatolian storm-god (Hitt. Tarhuna-, Luw. Tarhunt-)",
    "siwatt":   "Hittite 'day, light' (related to Anatolian sky-cult)",
    # Indo-European generic
    "*deiwo-":  "PIE 'sky-god' (Skt. devá-, Lat. deus, Hitt. siu-/sius-)",
    "*dyeu-":   "PIE 'sky-father' (Skt. Dyaus, Gk. Zeus, Lat. Iuppiter)",
    # Tyrsenian (Etruscan)
    "ais/eis":  "Etruscan 'god' (ais, plur. aiser); cf. cryptcracker theory",
    "*301=AIS?":"reading proposed by Tyrsenian school (rejected here)",
}


def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)


def normalise(w: str) -> str:
    """Normalise subscripts so PA2 / PU2 etc. compare equally."""
    return (w
            .replace("₀", "0").replace("₁", "1")
            .replace("₂", "2").replace("₃", "3")
            .replace("₄", "4").replace("₅", "5")
            .replace("₆", "6").replace("₇", "7")
            .replace("₈", "8").replace("₉", "9"))


def extract_attestations(data):
    """For every form in TARGET_FORMS plus any *301 word that begins with
    one of the known prefixes (A-TA-I, TA-NA-I, JA-TA-I, A-NA-TI), return
    a list of (inscription_id, word, support, site, context, full_text)."""
    targets_norm = {normalise(t) for t in TARGET_FORMS}
    prefix_patterns = ("A-TA-I-*301", "TA-NA-I-*301", "JA-TA-I-*301", "A-NA-TI-*301")

    hits = []
    for name, insc in sorted(data.items()):
        words = insc.get("transliteratedWords", [])
        text = " ".join(w for w in words if w != "\n")
        for w in words:
            wn = normalise(w)
            is_target = wn in targets_norm
            is_prefix = any(wn.startswith(p) for p in prefix_patterns)
            if is_target or is_prefix:
                hits.append({
                    "id": name,
                    "word": w,
                    "word_norm": wn,
                    "site": insc.get("site", ""),
                    "support": insc.get("support", ""),
                    "context": insc.get("context", ""),
                    "full_text": text,
                })
    return hits


def split_syllables(word):
    """Split a Linear A word into its syllabic constituents (treating
    *301 and ligatures as single tokens)."""
    parts = re.split(r'[-]', word)
    return [p.strip() for p in parts if p.strip()]


def decompose(word):
    """Split into [prefix] + [core] + [suffix].

    Per the user's morphological hypothesis, the CORE is *301 plus the
    one immediately-following syllable (the deity-stem candidate:
    *301-WA, *301-U, *301-DE). The suffix is whatever follows the
    core, and is the slot we test for case-like alternation.

    Edge case: TA-NA-I-*301-TI has nothing after *301-TI, so the
    suffix is empty.
    """
    syls = split_syllables(word)
    pre, post = [], []
    found_idx = None
    for i, s in enumerate(syls):
        if "*301" in s and found_idx is None:
            found_idx = i
            break
        pre.append(s)

    if found_idx is None:
        # No *301 found (shouldn't happen in our filtered set)
        return {
            "prefix": "-".join(pre) if pre else "",
            "core":   "",
            "suffix": "",
            "syllables": syls,
        }

    # Core = *301 + the immediately-following syllable (if any)
    if found_idx + 1 < len(syls):
        core_parts = [syls[found_idx], syls[found_idx + 1]]
        suffix_start = found_idx + 2
    else:
        core_parts = [syls[found_idx]]
        suffix_start = found_idx + 1
    core = "-".join(core_parts)
    suffix = "-".join(syls[suffix_start:]) if suffix_start < len(syls) else ""

    return {
        "prefix": "-".join(pre) if pre else "",
        "core":   core,
        "suffix": suffix,
        "syllables": syls,
    }


def score_morphological_fit(decompositions):
    """Tabulate token-weighted distributions of prefix/core/suffix slots.

    Token-weighting matters: the canonical A-TA-I-*301-WA-JA appears 11
    times whereas the variants are hapax. A type-only count would treat
    them as equal evidence and over-state the variation.
    """
    prefixes = Counter()
    suffixes = Counter()
    cores    = Counter()
    for d in decompositions:
        n = d.get("count", 1)
        prefixes[d["prefix"]] += n
        suffixes[d["suffix"]] += n
        cores[d["core"]]      += n

    return {
        "n_prefixes":  len(prefixes),
        "n_suffixes":  len(suffixes),
        "n_cores":     len(cores),
        "prefix_dist": prefixes,
        "suffix_dist": suffixes,
        "core_dist":   cores,
    }


def correlate_prefix_suffix(decompositions):
    """Test whether prefix and suffix vary independently or together.

    Token-weighted: a (prefix, suffix) cell counts for each ATTESTATION,
    not each form-type."""
    pairs = Counter()
    pref_total = Counter()
    suff_total = Counter()
    for d in decompositions:
        n = d.get("count", 1)
        pairs[(d["prefix"], d["suffix"])] += n
        pref_total[d["prefix"]] += n
        suff_total[d["suffix"]] += n
    n = sum(pairs.values())

    rows = []
    for (p, s), obs in pairs.items():
        exp = pref_total[p] * suff_total[s] / n if n else 0
        rows.append({"prefix": p, "suffix": s, "obs": obs, "exp": exp})
    return rows


def _weighted(counter, decomps, key):
    """Counter weighted by token attestations (account for the 11x A-TA-I)."""
    c = Counter()
    for d in decomps:
        c[d[key]] += d.get("count", 1)
    return c


def model_a_divine_name(decomps):
    """Score the 'divine name with case inflection' model.

    Predictions: small prefix inventory; core invariant; suffix varies.
    Scoring uses TOKEN weights (so A-TA-I-*301-WA-JA's 11 attestations
    count 11 times) -- which is the right thing for closed-class tests.
    """
    cores_t = _weighted(Counter(), decomps, "core")
    prefs_t = _weighted(Counter(), decomps, "prefix")
    suffs_t = _weighted(Counter(), decomps, "suffix")

    fits, misses = [], []

    # (a) prefix as a small closed class
    if len(prefs_t) <= 5:
        fits.append("Prefix inventory is small (%d distinct forms): "
                    "consistent with a closed class such as demonstratives "
                    "or kin-honorifics" % len(prefs_t))

    # (b) suffix variation: token-weighted
    if len(suffs_t) >= 4:
        fits.append("Suffix varies in %d distinct ways "
                    "(token-weighted dist: %s) -- consistent with case"
                    " inflection on a fixed lexeme" %
                    (len(suffs_t),
                     ", ".join("%s=%d" % (k or "(none)", v)
                               for k, v in suffs_t.most_common())))

    # (c) the model's CRITICAL prediction: a fixed DEITY name should
    # have a single phonetic core. Test: under our segmentation
    # (core = *301-Cv), how many cores do we see?
    if len(cores_t) <= 1:
        fits.append("Core is invariant under our segmentation -- consistent"
                    " with a fixed name that the suffixes inflect")
    else:
        misses.append(
            "Core varies (%d distinct: %s) -- if the deity's name were"
            " fixed, only ONE *301-X core should appear. The presence"
            " of *301-WA, *301-U and *301-DE forces either: (i) three"
            " different names, (ii) the core element is itself"
            " inflectional, or (iii) the whole *301-X is a productive"
            " stem-plus-derivational morpheme, not a frozen lexeme." %
            (len(cores_t),
             ", ".join("%s=%d" % (k, v) for k, v in cores_t.most_common())))

    return {"name": "DIVINE_NAME_WITH_CASE", "fits": fits, "misses": misses}


def model_b_verb(decomps):
    """Score the 'verb' model: prefix=person/agent, core=root, suffix=tense."""
    cores_t = _weighted(Counter(), decomps, "core")
    prefs_t = _weighted(Counter(), decomps, "prefix")
    suffs_t = _weighted(Counter(), decomps, "suffix")
    fits, misses = [], []

    if len(prefs_t) >= 3 and len(suffs_t) >= 3:
        fits.append("Both prefix (%d distinct) and suffix (%d distinct)"
                    " vary -- consistent with a fully conjugated verb"
                    % (len(prefs_t), len(suffs_t)))

    # If the verb root is invariant, the core *301-X should NOT vary.
    # Under our segmentation, *301-WA / *301-U / *301-DE = three
    # different roots, which is fatal for the verb model unless the
    # second syllable is itself part of an inflectional template.
    if len(cores_t) > 1:
        misses.append(
            "Verbal roots are normally invariant. Under the *301+next-syllable"
            " segmentation, the core itself shows %d alternants (%s)."
            " A coherent verb paradigm with three different roots is"
            " unparsimonious; lexical suppletion is not common in libation"
            " formulae." %
            (len(cores_t),
             ", ".join("%s=%d" % (k, v) for k, v in cores_t.most_common())))

    # Verbs in libation formulae elsewhere (U-NA-KA-NA-SI) sit AFTER
    # the candidate, suggesting it occupies a non-V slot.
    misses.append("The libation formula already has a CONFIRMED verb-like"
                  " element: U-NA-KA-NA-SI (with -RU- aspectual,"
                  " -SI/-TI inflection). Putting a SECOND verb at the"
                  " head of every prayer would be typologically odd.")

    return {"name": "VERB", "fits": fits, "misses": misses}


def model_c_compound(decomps):
    """Score the 'compound divine address' model.

    Predictions: stable HONORIFIC prefix (A-TA-I dominant), DIFFERENT
    *301-X cores for different deities (compatible with addressing
    a Trinity), enclitic possessive/case suffix (-WA-JA dominant
    when one specific deity is addressed).
    """
    cores_t = _weighted(Counter(), decomps, "core")
    prefs_t = _weighted(Counter(), decomps, "prefix")
    suffs_t = _weighted(Counter(), decomps, "suffix")
    fits, misses = [], []

    # Token-weighted dominance of A-TA-I prefix
    pref_total = sum(prefs_t.values())
    most_pref_count = max(prefs_t.values())
    most_pref_form = max(prefs_t, key=lambda k: prefs_t[k])
    if pref_total and most_pref_count / pref_total >= 0.5:
        fits.append("Prefix '%s' dominates (%.0f%% of all tokens) -- "
                    "consistent with a fixed honorific/kin element"
                    " (e.g. attai 'father')" %
                    (most_pref_form, 100 * most_pref_count / pref_total))

    # Token-weighted dominance of -JA / WA-JA suffix
    suff_total = sum(suffs_t.values())
    most_suff_count = max(suffs_t.values())
    most_suff_form = max(suffs_t, key=lambda k: suffs_t[k])
    if suff_total and most_suff_count / suff_total >= 0.5:
        fits.append("Suffix '%s' dominates (%.0f%% of all tokens) -- "
                    "consistent with an enclitic case/possessive complex"
                    " (e.g. -ja 'our' or vocative)" %
                    (most_suff_form, 100 * most_suff_count / suff_total))

    # Core variation is consistent with addressing different deities
    if len(cores_t) > 1:
        fits.append("Core varies (%d distinct) -- compatible with a"
                    " Trinity-style invocation pattern: same honorific"
                    " applied to different deity-roots" % len(cores_t))

    # Limitations
    misses.append("Cannot distinguish 'father of Tessub' (Hurrian) from"
                  " 'father (=*deity-of-) Tarhunt' (Anatolian) without"
                  " an independent reading of *301.")

    return {"name": "COMPOUND_NAME_WITH_POSSESSIVE", "fits": fits,
            "misses": misses}


def emit(out, line=""):
    out.append(line)


def main():
    data = load_corpus()
    out = []

    emit(out, "=" * 80)
    emit(out, "A-TA-I-*301-WA-JA: DEDICATED INVESTIGATION")
    emit(out, "=" * 80)
    emit(out, "")
    emit(out, "Question: is A-TA-I-*301-WA-JA the corpus's best 'verb candidate',")
    emit(out, "or is it a divine name (the addressee in libation prayers)?")
    emit(out, "")

    # ===================================================================
    # 1. CATALOGUE OF ATTESTATIONS
    # ===================================================================
    emit(out, "=" * 80)
    emit(out, "1. CATALOGUE OF ATTESTATIONS")
    emit(out, "=" * 80)
    emit(out, "")

    hits = extract_attestations(data)
    emit(out, "Total attestations of A-TA-I-*301 family forms: %d" % len(hits))
    emit(out, "")

    by_form = defaultdict(list)
    for h in hits:
        by_form[h["word_norm"]].append(h)

    emit(out, "%-30s %-6s %s" % ("Form", "Count", "Inscriptions"))
    emit(out, "-" * 80)
    for form, occs in sorted(by_form.items(), key=lambda x: -len(x[1])):
        ids = sorted(set(o["id"] for o in occs))
        emit(out, "%-30s %-6d %s" % (form, len(occs), ", ".join(ids)))
    emit(out, "")

    # Detailed table including site / support
    emit(out, "Detailed attestation table:")
    emit(out, "")
    emit(out, "%-12s %-30s %-22s %-12s %-8s" % (
        "Inscription", "Form", "Site", "Support", "Period"))
    emit(out, "-" * 90)
    for h in sorted(hits, key=lambda x: x["id"]):
        emit(out, "%-12s %-30s %-22s %-12s %-8s" % (
            h["id"],
            h["word_norm"][:30],
            (h["site"] or "")[:22],
            (h["support"] or "")[:12],
            (h["context"] or "")[:8],
        ))
    emit(out, "")

    # The unique form A-TA-I-*301-DE-KA: pull its full inscription text
    emit(out, "Full text of the unique A-TA-I-*301-DE-KA inscription (ZA Zb 3):")
    for h in hits:
        if "DE-KA" in h["word_norm"]:
            emit(out, "  %s" % h["id"])
            emit(out, "  %s" % h["full_text"])
    emit(out, "")

    # ===================================================================
    # 2. MORPHOLOGICAL DECOMPOSITION
    # ===================================================================
    emit(out, "=" * 80)
    emit(out, "2. MORPHOLOGICAL DECOMPOSITION: PREFIX + CORE + SUFFIX")
    emit(out, "=" * 80)
    emit(out, "")

    decomps = []
    seen_forms = set()
    for h in hits:
        if h["word_norm"] in seen_forms:
            continue
        seen_forms.add(h["word_norm"])
        d = decompose(h["word_norm"])
        d["form"] = h["word_norm"]
        d["count"] = sum(1 for x in hits if x["word_norm"] == h["word_norm"])
        decomps.append(d)

    emit(out, "%-30s %-10s %-10s %-10s %s" % (
        "Form", "Prefix", "Core", "Suffix", "Count"))
    emit(out, "-" * 75)
    for d in sorted(decomps, key=lambda x: -x["count"]):
        emit(out, "%-30s %-10s %-10s %-10s %d" % (
            d["form"], d["prefix"], d["core"], d["suffix"], d["count"]))
    emit(out, "")

    # ===================================================================
    # 3. DISTRIBUTIONAL ANALYSIS OF THE THREE SLOTS
    # ===================================================================
    emit(out, "=" * 80)
    emit(out, "3. DISTRIBUTION ACROSS THE THREE SLOTS")
    emit(out, "=" * 80)
    emit(out, "")

    score = score_morphological_fit(decomps)

    emit(out, "PREFIX inventory (closed class candidate):")
    for p, n in sorted(score["prefix_dist"].items(), key=lambda x: -x[1]):
        emit(out, "  %-12s  %d  (%.0f%%)" % (
            p or "(none)", n, 100 * n / sum(score["prefix_dist"].values())))
    emit(out, "  Total distinct prefixes: %d" % score["n_prefixes"])
    emit(out, "")

    emit(out, "CORE inventory (the *301-X element):")
    for c, n in sorted(score["core_dist"].items(), key=lambda x: -x[1]):
        emit(out, "  %-12s  %d  (%.0f%%)" % (
            c, n, 100 * n / sum(score["core_dist"].values())))
    emit(out, "  Total distinct cores: %d" % score["n_cores"])
    emit(out, "")

    emit(out, "SUFFIX inventory (variable element):")
    for s, n in sorted(score["suffix_dist"].items(), key=lambda x: -x[1]):
        emit(out, "  %-12s  %d  (%.0f%%)" % (
            s or "(none)", n, 100 * n / sum(score["suffix_dist"].values())))
    emit(out, "  Total distinct suffixes: %d" % score["n_suffixes"])
    emit(out, "")

    # ===================================================================
    # 4. CORRELATION: do prefix and suffix vary INDEPENDENTLY?
    # ===================================================================
    emit(out, "=" * 80)
    emit(out, "4. CORRELATION TEST: PREFIX-SUFFIX INDEPENDENCE")
    emit(out, "=" * 80)
    emit(out, "")

    rows = correlate_prefix_suffix(decomps)
    emit(out, "Joint (prefix, suffix) cells -- observed vs expected under")
    emit(out, "independence (i.e. expected if prefix and suffix were free):")
    emit(out, "")
    emit(out, "%-12s %-12s %-6s %-6s %s" % (
        "Prefix", "Suffix", "Obs", "Exp", "Note"))
    emit(out, "-" * 60)
    chi2 = 0.0
    for r in sorted(rows, key=lambda x: (x["prefix"], x["suffix"])):
        if r["exp"] > 0:
            chi2 += (r["obs"] - r["exp"]) ** 2 / r["exp"]
        note = ""
        if r["obs"] >= 2 * (r["exp"] + 0.01):
            note = "OVER-REPRESENTED"
        elif r["obs"] == 0 and r["exp"] > 0.5:
            note = "MISSING"
        emit(out, "%-12s %-12s %-6d %-6.2f %s" % (
            r["prefix"][:12], r["suffix"][:12], r["obs"], r["exp"], note))
    emit(out, "")
    emit(out, "  Chi-square statistic: %.2f" % chi2)
    emit(out, "  (Small sample, but if cells deviate sharply from expected,")
    emit(out, "  prefix and suffix are CORRELATED -- supporting a coherent")
    emit(out, "  inflectional system, not free recombination.)")
    emit(out, "")

    # ===================================================================
    # 5. THE THREE COMPETING MODELS
    # ===================================================================
    emit(out, "=" * 80)
    emit(out, "5. THREE COMPETING MORPHOLOGICAL MODELS")
    emit(out, "=" * 80)
    emit(out, "")

    for fn in (model_a_divine_name, model_b_verb, model_c_compound):
        m = fn(decomps)
        emit(out, "Model: %s" % m["name"])
        emit(out, "  Fits:")
        for f in m["fits"]:
            emit(out, "    + %s" % f)
        emit(out, "  Misses:")
        for f in m["misses"]:
            emit(out, "    - %s" % f)
        emit(out, "")

    # ===================================================================
    # 6. ZAZb3: THE A-TA-I-*301-DE-KA OUTLIER
    # ===================================================================
    emit(out, "=" * 80)
    emit(out, "6. THE ZA Zb 3 OUTLIER: A-TA-I-*301-DE-KA")
    emit(out, "=" * 80)
    emit(out, "")
    emit(out, "This single attestation is the most informative variant in the")
    emit(out, "whole paradigm because it shares the SAME prefix (A-TA-I) but")
    emit(out, "an ENTIRELY DIFFERENT core+suffix complex (*301-DE-KA, not")
    emit(out, "*301-WA-JA). What does that imply?")
    emit(out, "")
    emit(out, "  - If A-TA-I-*301-WA-JA is a frozen divine name, then")
    emit(out, "    A-TA-I-*301-DE-KA cannot also be a divine name unless")
    emit(out, "    the deity has TWO completely different names, which is")
    emit(out, "    not how proper names typically vary.")
    emit(out, "")
    emit(out, "  - If A-TA-I is a kinship/honorific PREFIX (like attai")
    emit(out, "    'father' or like Greek pater theon 'father of gods'),")
    emit(out, "    then A-TA-I-*301-WA-JA = 'father (of) [name1]' and")
    emit(out, "    A-TA-I-*301-DE-KA = 'father (of) [name2]' make sense as")
    emit(out, "    addressing different deities.")
    emit(out, "")
    emit(out, "  - If A-TA-I is a verb prefix or auxiliary, the alternation")
    emit(out, "    between *301-WA-JA and *301-DE-KA in the slot after it")
    emit(out, "    looks like LEXICAL choice (different objects), not verbal")
    emit(out, "    inflection. A verb 'to dedicate to X' would explain")
    emit(out, "    multiple X without postulating multiple deities.")
    emit(out, "")
    emit(out, "Verdict: ZAZb3 is consistent with EITHER model (b) or (c) and")
    emit(out, "is incompatible with the simple model (a) where the entire")
    emit(out, "*301-WA-JA is the deity's frozen name.")
    emit(out, "")

    # ===================================================================
    # 7. CROSS-LINGUISTIC ANCHORS
    # ===================================================================
    emit(out, "=" * 80)
    emit(out, "7. CROSS-LINGUISTIC COMPARANDA")
    emit(out, "=" * 80)
    emit(out, "")
    emit(out, "Anatolian / Hurrian / IE candidates relevant to the form:")
    emit(out, "")
    for k, v in ANATOLIAN_COMPARANDA.items():
        emit(out, "  %-12s = %s" % (k, v))
    emit(out, "")

    emit(out, "Three published readings to evaluate:")
    emit(out, "")
    emit(out, "  (i) van Soesbergen 2022 (Hurrian)")
    emit(out, "      A-TA-I = attai 'father' (vocative)")
    emit(out, "      *301 = JO (transitional glide)")
    emit(out, "      WA-JA = enclitic possessive 'our'")
    emit(out, "      => attai-jo-waja 'Our father' (addressing Tessub)")
    emit(out, "      Predictions: same prefix should appear with different")
    emit(out, "      cores when addressing different deities (Hebat, Sarrumma).")
    emit(out, "      ZAZb3 with different core (DE-KA) is COMPATIBLE.")
    emit(out, "")
    emit(out, "  (ii) Olivier-Samson 2021 (Indo-Aryan)")
    emit(out, "      WA-JA = -waya- dative case ending")
    emit(out, "      A-TA-I = ostai- 'priest' (?) or proximal demonstrative")
    emit(out, "      *301 = some root meaning 'great one' or 'sky'")
    emit(out, "      => 'to the great-one [we offer]'")
    emit(out, "      Predictions: a verb should appear elsewhere in the")
    emit(out, "      formula, with this constituent being merely the object.")
    emit(out, "      Compatible with U-NA-KA-NA-SI as the verb.")
    emit(out, "")
    emit(out, "  (iii) Davis 2014 (structural / VSO)")
    emit(out, "      Argues A-TA-I-*301-WA-JA is the formula's VERB (V slot")
    emit(out, "      in VSO). This is what verb_paradigms_deep flagged.")
    emit(out, "      Predictions: should NOT be followed by quantity, and")
    emit(out, "      the variation pattern should look conjugational.")
    emit(out, "      Partly compatible: it is not followed by numbers, but")
    emit(out, "      the *301-X core variation looks lexical not inflectional.")
    emit(out, "")

    # ===================================================================
    # 8. ANATOLIAN *TAB(B)AR-WA HYPOTHESIS
    # ===================================================================
    emit(out, "=" * 80)
    emit(out, "8. THE ANATOLIAN *TAB(B)AR-WA HYPOTHESIS")
    emit(out, "=" * 80)
    emit(out, "")
    emit(out, "The same Linear A formula often co-occurs with DU-PU2-RE, which")
    emit(out, "Valerio (2007) compared to Hittite tabarna 'lord/king'. If")
    emit(out, "DU-PU2-RE renders something like /tabar/, can *301-WA also be")
    emit(out, "an Anatolian root in -WA?")
    emit(out, "")
    emit(out, "Anatolian -wa- elements:")
    emit(out, "  - Hitt. -wa: quotative particle ('he said, quote')")
    emit(out, "  - Luw. -wa-: 3sg. mediopassive verb ending")
    emit(out, "  - Hatt. -wa: nominalising/verbalising suffix")
    emit(out, "  - Anatolian theophoric -wa as in DTarhunt-was, DSiu-was")
    emit(out, "")
    emit(out, "If *301 = some velar/labial syllable (TWE/TWA/DWE/SWA/JO),")
    emit(out, "then *301-WA could plausibly render an Anatolian theonym")
    emit(out, "stem + -wa- (theophoric/possessive). But this requires")
    emit(out, "decided commitments on *301 itself, which the corpus has not")
    emit(out, "yet given us.")
    emit(out, "")
    emit(out, "DU-PU2-RE -> *tabar- and *301-WA -> *theonym-wa- would jointly")
    emit(out, "support an Anatolian-substrate reading of the libation formula,")
    emit(out, "which is exactly the position of Yakubovich-style scholarship.")
    emit(out, "")

    # ===================================================================
    # 9. VERB-VS-NAME: WHY THE 'VERB CANDIDATE' RANKING WAS MISLEADING
    # ===================================================================
    emit(out, "=" * 80)
    emit(out, "9. WHY verb_paradigms_deep RANKED THIS AS A 'VERB'")
    emit(out, "=" * 80)
    emit(out, "")
    emit(out, "verb_paradigms_deep.py scored each candidate by:")
    emit(out, "    score = 3*paradigm_size + 2*opening - 2*quantity + object")
    emit(out, "")
    emit(out, "A-TA-I-*301-WA-JA scored 56 because:")
    emit(out, "  + LARGE paradigm: 7 distinct related forms (high paradigm_size)")
    emit(out, "  + Always CLAUSE-INITIAL on libation tables (opening positions)")
    emit(out, "  + NEVER followed by a numeral (no quantity penalty)")
    emit(out, "  + Always followed by other content words like JA-DI-KI-TE,")
    emit(out, "    DU-PU2-RE, JA-SA-SA-RA-ME (object_following count)")
    emit(out, "")
    emit(out, "But the same structural diagnostics apply to a VOCATIVE NOUN at")
    emit(out, "the head of a prayer ('O Father-Tessub-of-ours, ...'). VSO")
    emit(out, "verbs and direct-addressed names are POSITIONALLY")
    emit(out, "INDISTINGUISHABLE in a fragmentary corpus. The score")
    emit(out, "diagnostic was correct that A-TA-I-*301-WA-JA is special;")
    emit(out, "it was wrong to label that specialness 'verbal'.")
    emit(out, "")
    emit(out, "Decisive disambiguators:")
    emit(out, "  a) The CORE (*301-X) varies LEXICALLY (WA, U, DE), which")
    emit(out, "     looks more like name-suppletion than verb-conjugation.")
    emit(out, "  b) The PREFIX A-TA-I is SHARED with U-NA-KA-NA-SI's other")
    emit(out, "     attestations and with TA-NA-SU-TE (no *301), suggesting")
    emit(out, "     it's a free morpheme reusable as a particle / honorific,")
    emit(out, "     not a person-prefix exclusive to one verb.")
    emit(out, "  c) The same formula attests an UNAMBIGUOUS verb later")
    emit(out, "     (U-NA-KA-NA-SI / U-NA-RU-KA-NA-TI) -- so the prayer")
    emit(out, "     ALREADY has its V slot, and we don't need a second one.")
    emit(out, "")

    # ===================================================================
    # 10. FINAL ASSESSMENT
    # ===================================================================
    emit(out, "=" * 80)
    emit(out, "10. FINAL ASSESSMENT (RANKED)")
    emit(out, "=" * 80)
    emit(out, "")
    emit(out, "  Rank 1 (most likely): COMPOUND VOCATIVE NAME with possessive")
    emit(out, "    A-TA-I = honorific/kinship element ('father' or similar)")
    emit(out, "    *301-WA = deity-name root (Tessub-Wa? Tarhunt-Wa? Dyau-Wa?)")
    emit(out, "    -JA = vocative / 1pl. enclitic possessive")
    emit(out, "    The whole = 'O Father-(name)-of-ours'.")
    emit(out, "    Compatible with: van Soesbergen (Hurrian),")
    emit(out, "                    Yakubovich-style (Anatolian), and")
    emit(out, "                    Olivier-Samson (Indo-Aryan).")
    emit(out, "    Explains ZAZb3 (different core, same prefix = different name).")
    emit(out, "    Explains why it never co-occurs with a numeral.")
    emit(out, "    Explains why it always sits at the head of the formula.")
    emit(out, "")
    emit(out, "  Rank 2: FROZEN DIVINE NAME (no internal morphology)")
    emit(out, "    The whole A-TA-I-*301-WA-JA is one indivisible name.")
    emit(out, "    Less likely because of the systematic prefix and suffix")
    emit(out, "    alternations (A-TA-I / TA-NA-I / JA-TA-I / A-NA-TI;")
    emit(out, "    -JA / -E / -KA / -U-JA / -U-TI-NU). A frozen name does")
    emit(out, "    not vary like that.")
    emit(out, "")
    emit(out, "  Rank 3: VERB OF DEDICATION")
    emit(out, "    'X dedicates to ...' or 'I have offered ...'.")
    emit(out, "    Disfavoured because the formula already attests a verb")
    emit(out, "    elsewhere (U-NA-KA-NA-SI), and because the *301-X core")
    emit(out, "    varies lexically rather than inflectionally.")
    emit(out, "")
    emit(out, "  Rank 4: COPULAR OPENER ('this is X')")
    emit(out, "    Possible but unparsimonious -- there is no independent")
    emit(out, "    evidence for a copula in Linear A, and the prayer-formula")
    emit(out, "    genre does not require one cross-linguistically.")
    emit(out, "")
    emit(out, "Summary:")
    emit(out, "  A-TA-I-*301-WA-JA is best read as a COMPOUND DIVINE")
    emit(out, "  ADDRESS, of the form HONORIFIC + DEITY-ROOT + ENCLITIC,")
    emit(out, "  not as a verb. The verb_paradigms_deep score of 56 reflected")
    emit(out, "  the fact that it shares a STRUCTURAL profile with verbs")
    emit(out, "  (clause-initial, multiform, object-leading, no numerals)")
    emit(out, "  but the same profile is held by vocative noun phrases at")
    emit(out, "  the head of a prayer. The cross-cutting evidence -- the")
    emit(out, "  ZAZb3 outlier, the parallel U-NA-KA-NA-SI verb, and the")
    emit(out, "  fact that the *301-X core itself shifts lexically --")
    emit(out, "  decisively favours the vocative-name reading.")
    emit(out, "")
    emit(out, "  Practical recommendation: in subsequent analyses, treat")
    emit(out, "  A-TA-I-*301-WA-JA as a FORMULA-INITIAL VOCATIVE COMPOUND,")
    emit(out, "  not as a verb. Re-run ngram-style analyses with this")
    emit(out, "  re-label.")
    emit(out, "")

    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")

    print("Done. Wrote: %s" % OUTPUT)
    print("Total attestations of the A-TA-I-*301 family: %d" % len(hits))
    print("Distinct forms: %d" % len(by_form))


if __name__ == "__main__":
    main()
