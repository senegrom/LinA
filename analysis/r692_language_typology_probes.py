"""
R692 -- LANGUAGE-TYPOLOGY PROBE BATTERY: SIX NEW WAYS TO ASK ABOUT THE LANGUAGE
================================================================================

Purpose. The programme knows the administrative FUNCTION of Linear A texts and
almost nothing about the LANGUAGE. Reading attempts have failed or were
underpowered (R688). This round takes a different tack: it does not try to read
anything; it asks six structural questions that a language answers whether or
not we can read it, each with a permutation null and, where the data allow, a
Linear B comparator run through the identical code (Greek: known inflecting
language, known onomasticon). A DETECTED signal is a lead for a full round; a
clean NOT_DETECTED closes a door. Ideas, not readings, are the product.

Probes (none previously run in this repository; R411/R463 entropy typology,
R510 affix-slot correlation and R525 entry ordering are the nearest neighbours
and are cited where relevant):

  Q1  ONOMASTIC FORMANTS SHARED WITH LINEAR B NAMES. Minoan names survive in
      Linear B (the classic argument for a substrate onomasticon). R644 found
      no EXACT homograph enrichment. Formants are weaker and more plausible:
      names adapted into Greek keep stems and change endings. Statistic: the
      share of Linear A ENTRY-word types (words immediately followed by a
      numeral or a logogram+numeral: the personal-name slot of R485) whose
      initial two-sign element occurs as the initial element of a Linear B
      NAME-slot word, minus the same share against Linear B NON-name words
      (size-matched by the label permutation). Null: permute the name /
      non-name labels over Linear B word types 10,000 times. Same for final
      two-sign elements. Contrast: Linear A NON-entry words through the same
      test (an onomastic effect should be entry-specific).
  Q2  PHONOLOGICAL ORDERING OF LIST ENTRIES. R525 tested quantity-sort and
      commodity grouping, never sound. Within each tablet with >= 4 distinct
      entry words, count adjacent entry pairs sharing the initial sign, the
      initial consonant series, the initial vowel, or the final sign. Null:
      permute entry order within each tablet 10,000 times. No LB comparator
      (no LB layout in-repo).
  Q3  POSITION-RESTRICTED SIGN INVENTORIES. A language with a closed set of
      grammatical endings shows signs confined to word-final position. Count
      signs (>= 5 occurrences in words of >= 2 signs) with >= 80% of their
      occurrences word-final, and likewise word-initial. Null: shuffle signs
      within each word (positions random, sign multiset per word fixed),
      10,000 times. Linear B comparator.
  Q4  EXACT-SYLLABLE REDUPLICATION vs the OCP baseline. R528/R536 found a
      deficit of adjacent same-onset signs. Does exact repetition (SA-SA,
      PA3-PA3, DI-DI, KI-KI) escape that deficit? Statistic: adjacent
      identical-sign pairs within words vs the within-word shuffle null, and
      the ratio (identical pairs)/(same-onset different-vowel pairs) against
      the same null. Linear B comparator.
  Q5  REGISTER SUB-INVENTORY. Do libation (stone-vessel / Za) word types use a
      different sign sub-inventory from administrative word types? G-statistic
      of sign frequencies over word TYPES by register; null: permute register
      labels over word types 10,000 times. Descriptive (small libation
      vocabulary); a large effect would suggest register- or language-
      variety differences worth a full round.
  Q6  DIRECTIONAL CONDITIONAL ENTROPY. H(final sign | penultimate) minus
      H(initial sign | second) on words of >= 2 signs, Linear A vs Linear B,
      with the within-word shuffle null. Suffixing languages concentrate
      grammatical material at the end (lower final conditional entropy
      relative to initial). Descriptive companion to R411/R463.

Pre-registration (fixed before the run): per-probe alpha 0.01 (six probes;
Bonferroni 0.0083 also reported). Label/order permutations 10,000 (Q1, Q2,
Q5); within-word sign shuffles 2,000 (Q3, Q4, Q6 -- each shuffle re-scores
~5,000 words), so the smallest reportable p there is 0.0005. Outcome labels: DETECTED (p < 0.01 and
effect direction as stated), NOT_DETECTED (p >= 0.01 with adequate n), or
UNDERPOWERED (n gate failed: Q1 needs >= 100 LA entry types; Q2 needs >= 30
tablets; Q3/Q4/Q6 need >= 300 words; Q5 needs >= 25 libation types). Linear B
comparators are reported, not scored. Verdict = the list of DETECTED probes.

Claim ceiling. Structure and typology only. No sign value, reading, gloss, or
language affiliation follows from any probe; Q1 in particular measures shared
name-formants, not identity of names or languages. Standard library only;
deterministic (seed fixed).
"""
from __future__ import annotations

import collections
import hashlib
import importlib.util
import json
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("r687", ROOT / "analysis" / "r687_grid_consistency_minimal_pairs.py")
r687 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r687)

CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
LB_LEXICON = ROOT / "data" / "external" / "zolden" / "lb_lexicon.tsv"
LB_NAMES = ROOT / "data" / "external" / "zolden" / "lb_name_slots.tsv"
OUT_DIR = ROOT / "reports" / "r692"
OUT_JSON = OUT_DIR / "typology_probes.json"
OUT_TSV = OUT_DIR / "probe_summary.tsv"
OUT_RESULTS = ROOT / "analysis" / "r692_language_typology_probes_results.txt"

SEED = 69220260902
N_PERM = 10000          # label / order permutations (Q1, Q2, Q5)
N_PERM_SHUFFLE = 2000   # within-word sign shuffles (Q3, Q4, Q6; each shuffle re-scores ~5,000 words)
ALPHA = 0.01
LACUNA = "\U0001076B"
DIVIDER = "\U00010101"
SUBS = str.maketrans({"₂": "2", "₃": "3"})
NUMERAL_RE = re.compile(r"^\d+$|^[¹²³⁴⁵⁶⁷⁸⁹⁰]+⁄[₀-₉]+$|^\d+[¹²³⁴⁵⁶⁷⁸⁹⁰]*⁄?[₀-₉]*$")
FRACTION_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉")
LA_SIGN_RE = re.compile(r"[A-Z]+[AEIOU][₂₃]?|[AEIOU][₂₃]?|\*\d+[A-Z]?")
PLAIN_RE = re.compile(r"([A-Z]*)([AEIOU])\d?")

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line)


def pval(k: int, n: int = N_PERM) -> float:
    return (k + 1) / (n + 1)


# ----------------------------------------------------------------------------
# tokens
# ----------------------------------------------------------------------------

def is_numeral(tok: str) -> bool:
    return bool(tok) and all(c.isdigit() or c in FRACTION_CHARS for c in tok)


def is_syllabic(tok: str, glyph: str) -> bool:
    if "-" not in tok or LACUNA in glyph or any(c in tok for c in "[]?+"):
        return False
    return all(s and LA_SIGN_RE.fullmatch(s) for s in tok.split("-"))


def is_logogram(tok: str) -> bool:
    return bool(tok) and "-" not in tok and tok not in (DIVIDER, "\n") and not is_numeral(tok) and tok.upper() == tok


def norm_sign(s: str) -> str:
    return s.translate(SUBS).upper()


def cv(sign: str):
    m = PLAIN_RE.fullmatch(norm_sign(sign))
    if not m:
        return None
    return (m.group(1) or "VOWEL", m.group(2))


def load_la_layout():
    """Per record: ordered content tokens with classes; entry words; register.

    NOTE (R702): 'support' and 'register' here come from the RAW lineara.xyz metadata, which tags the
    Zakros tablets ZA 1-33 (and three Zakros clay vessels) 'Stone vessel'. The published R692 numbers
    were computed on it and are kept as published; for any support- or register-gated work use
    r702_zakros_mistag_correction.load_la_layout_corrected() (the adopted R654 overlay applied).
    """
    data = json.loads(CORPUS.read_text(encoding="utf-8"))
    records = []
    for key, rec in data.items():
        tw = rec.get("transliteratedWords") or []
        gw = rec.get("words") or []
        if len(tw) != len(gw):
            continue
        toks = []
        for t, g in zip(tw, gw):
            if t == DIVIDER:
                continue
            if t == "\n":
                toks.append(("NL", t))
            elif is_numeral(t):
                toks.append(("NUM", t))
            elif is_syllabic(t, g):
                toks.append(("SYL", t))
            elif is_logogram(t):
                toks.append(("LOGO", t))
            else:
                toks.append(("OTH", t))
        support = rec.get("support", "")
        register = "LIBATION" if (support == "Stone vessel" or "Za" in key) else ("ADMIN" if support == "Tablet" else "OTHER")
        entries = []
        non_entries = []
        for i, (cls, t) in enumerate(toks):
            if cls != "SYL":
                continue
            nxt = [c for c, _ in toks[i + 1:i + 3]]
            if (nxt[:1] == ["NUM"]) or (nxt[:2] == ["LOGO", "NUM"]):
                entries.append(t)
            else:
                non_entries.append(t)
        records.append({"id": key, "support": support, "register": register, "entries": entries,
                        "non_entries": non_entries, "words": [t for c, t in toks if c == "SYL"]})
    return records


def load_lb():
    lex = collections.Counter()
    with LB_LEXICON.open(encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if len(parts) >= 2 and re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)+", parts[0]):
                lex[parts[0].upper()] += int(parts[1])
    names = set()
    with LB_NAMES.open(encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            wd = line.rstrip("\n").split("\t")[0]
            if re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)+", wd):
                names.add(wd.upper())
    return lex, names


def signs_of(word: str) -> list[str]:
    return [norm_sign(s) for s in word.split("-")]


# ----------------------------------------------------------------------------
# Q1 formants
# ----------------------------------------------------------------------------

def formant_probe(la_types: set[str], lb_words: list[str], lb_names: set[str], rng, label: str):
    la_init = {tuple(signs_of(t)[:2]) for t in la_types if len(signs_of(t)) >= 3}
    la_fin = {tuple(signs_of(t)[-2:]) for t in la_types if len(signs_of(t)) >= 3}
    lb_elems = []
    for wd in lb_words:
        s = signs_of(wd)
        if len(s) >= 3:
            lb_elems.append((wd in lb_names, tuple(s[:2]), tuple(s[-2:])))
    n_names = sum(1 for is_name, _, _ in lb_elems if is_name)

    def shares(flags):
        init_names = {e[1] for f, e in zip(flags, lb_elems) if f}
        init_non = {e[1] for f, e in zip(flags, lb_elems) if not f}
        fin_names = {e[2] for f, e in zip(flags, lb_elems) if f}
        fin_non = {e[2] for f, e in zip(flags, lb_elems) if not f}
        si = (sum(1 for x in la_init if x in init_names) / len(la_init), sum(1 for x in la_init if x in init_non) / len(la_init)) if la_init else (0, 0)
        sf = (sum(1 for x in la_fin if x in fin_names) / len(la_fin), sum(1 for x in la_fin if x in fin_non) / len(la_fin)) if la_fin else (0, 0)
        return si, sf

    flags = [is_name for is_name, _, _ in lb_elems]
    (oi_n, oi_x), (of_n, of_x) = shares(flags)
    d_init, d_fin = oi_n - oi_x, of_n - of_x
    # descriptive: LA elements found among LB NAME elements but not among LB non-name elements
    init_names_actual = {e[1] for f, e in zip(flags, lb_elems) if f}
    init_non_actual = {e[1] for f, e in zip(flags, lb_elems) if not f}
    fin_names_actual = {e[2] for f, e in zip(flags, lb_elems) if f}
    fin_non_actual = {e[2] for f, e in zip(flags, lb_elems) if not f}
    exclusive_init = sorted("-".join(x) for x in la_init if x in init_names_actual and x not in init_non_actual)
    exclusive_fin = sorted("-".join(x) for x in la_fin if x in fin_names_actual and x not in fin_non_actual)
    ge_i = ge_f = 0
    sum_i = sum_f = 0.0
    for _ in range(N_PERM):
        rng.shuffle(flags)
        (pi_n, pi_x), (pf_n, pf_x) = shares(flags)
        ge_i += (pi_n - pi_x) >= d_init
        ge_f += (pf_n - pf_x) >= d_fin
        sum_i += pi_n - pi_x
        sum_f += pf_n - pf_x
    return {
        "label": label, "la_types": len(la_types), "la_init_elements": len(la_init), "la_final_elements": len(la_fin),
        "lb_words_used": len(lb_elems), "lb_names_used": n_names,
        "initial": {"share_vs_names": oi_n, "share_vs_nonnames": oi_x, "difference": d_init,
                    "null_mean_difference": sum_i / N_PERM, "p": pval(ge_i)},
        "final": {"share_vs_names": of_n, "share_vs_nonnames": of_x, "difference": d_fin,
                  "null_mean_difference": sum_f / N_PERM, "p": pval(ge_f)},
        "exclusive_initial_elements": exclusive_init,
        "exclusive_final_elements": exclusive_fin,
    }


# ----------------------------------------------------------------------------
# Q2 ordering
# ----------------------------------------------------------------------------

def ordering_probe(records, rng):
    tablets = []
    for rec in records:
        if rec["support"] != "Tablet":
            continue
        seq = []
        for t in rec["entries"]:
            if not seq or seq[-1] != t:
                seq.append(t)
        if len(set(seq)) >= 4:
            tablets.append(seq)

    def score(seqs):
        same_init = same_series = same_vowel = same_final = pairs = 0
        for seq in seqs:
            for a, b in zip(seq, seq[1:]):
                if a == b:
                    continue
                pairs += 1
                sa, sb = signs_of(a), signs_of(b)
                same_init += sa[0] == sb[0]
                ca, cb = cv(sa[0]), cv(sb[0])
                if ca and cb:
                    same_series += ca[0] == cb[0]
                    same_vowel += ca[1] == cb[1]
                same_final += sa[-1] == sb[-1]
        return pairs, same_init, same_series, same_vowel, same_final

    obs = score(tablets)
    ge = [0, 0, 0, 0]
    sums = [0.0, 0.0, 0.0, 0.0]
    for _ in range(N_PERM):
        shuffled = []
        for seq in tablets:
            s = list(seq)
            rng.shuffle(s)
            shuffled.append(s)
        p = score(shuffled)
        for k in range(4):
            ge[k] += p[k + 1] >= obs[k + 1]
            sums[k] += p[k + 1]
    keys = ["same_initial_sign", "same_initial_series", "same_initial_vowel", "same_final_sign"]
    return {"tablets": len(tablets), "adjacent_pairs": obs[0],
            **{k: {"observed": obs[i + 1], "null_mean": sums[i] / N_PERM, "p": pval(ge[i])} for i, k in enumerate(keys)}}


# ----------------------------------------------------------------------------
# Q3 / Q4 / Q6 within-word shuffle probes
# ----------------------------------------------------------------------------

def within_word_stats(words: list[list[str]], min_occ: int = 5):
    pos = collections.defaultdict(lambda: [0, 0, 0])  # initial, final, total (words >= 2)
    ident = onset_diff = adj = 0
    fin_ctx = collections.Counter()
    fin_joint = collections.Counter()
    init_ctx = collections.Counter()
    init_joint = collections.Counter()
    for s in words:
        if len(s) < 2:
            continue
        for i, x in enumerate(s):
            pos[x][2] += 1
            if i == 0:
                pos[x][0] += 1
            if i == len(s) - 1:
                pos[x][1] += 1
        for a, b in zip(s, s[1:]):
            adj += 1
            if a == b:
                ident += 1
            else:
                ca, cb = cv(a), cv(b)
                if ca and cb and ca[0] == cb[0]:
                    onset_diff += 1
        fin_ctx[s[-2]] += 1
        fin_joint[(s[-2], s[-1])] += 1
        init_ctx[s[1]] += 1
        init_joint[(s[1], s[0])] += 1
    final_restricted_signs = sorted(x for x, (i, f, n) in pos.items() if n >= min_occ and f / n >= 0.8)
    initial_restricted_signs = sorted(x for x, (i, f, n) in pos.items() if n >= min_occ and i / n >= 0.8)
    final_restricted = len(final_restricted_signs)
    initial_restricted = len(initial_restricted_signs)

    def cond_entropy(joint, ctx):
        tot = sum(joint.values())
        h = 0.0
        for (c, x), k in joint.items():
            h -= (k / tot) * math.log2(k / ctx[c])
        return h

    return {"final_restricted": final_restricted, "initial_restricted": initial_restricted,
            "final_restricted_signs": final_restricted_signs, "initial_restricted_signs": initial_restricted_signs,
            "identical_adjacent": ident, "same_onset_diff_vowel": onset_diff, "adjacent_pairs": adj,
            "h_final_given_penult": cond_entropy(fin_joint, fin_ctx), "h_initial_given_second": cond_entropy(init_joint, init_ctx)}


def shuffle_probes(words: list[list[str]], rng, label: str):
    obs = within_word_stats(words)
    keys = ["final_restricted", "initial_restricted", "identical_adjacent", "same_onset_diff_vowel"]
    ge = collections.Counter()
    le = collections.Counter()
    sums = collections.Counter()
    asym_obs = obs["h_final_given_penult"] - obs["h_initial_given_second"]
    asym_ge = asym_le = 0
    asym_sum = 0.0
    for _ in range(N_PERM_SHUFFLE):
        shuffled = []
        for s in words:
            t = list(s)
            rng.shuffle(t)
            shuffled.append(t)
        p = within_word_stats(shuffled)
        for k in keys:
            ge[k] += p[k] >= obs[k]
            le[k] += p[k] <= obs[k]
            sums[k] += p[k]
        a = p["h_final_given_penult"] - p["h_initial_given_second"]
        asym_ge += a >= asym_obs
        asym_le += a <= asym_obs
        asym_sum += a
    n = N_PERM_SHUFFLE
    out = {"label": label, "words": len([s for s in words if len(s) >= 2]), "permutations": n,
           "final_restricted_signs": obs["final_restricted_signs"], "initial_restricted_signs": obs["initial_restricted_signs"]}
    for k in keys:
        out[k] = {"observed": obs[k], "null_mean": sums[k] / n, "p_greater": pval(ge[k], n), "p_less": pval(le[k], n)}
    ident_ratio = obs["identical_adjacent"] / obs["same_onset_diff_vowel"] if obs["same_onset_diff_vowel"] else None
    out["identical_over_same_onset_ratio"] = ident_ratio
    out["entropy"] = {"h_final_given_penult": obs["h_final_given_penult"], "h_initial_given_second": obs["h_initial_given_second"],
                      "asymmetry_final_minus_initial": asym_obs, "null_mean_asymmetry": asym_sum / n,
                      "p_less": pval(asym_le, n), "p_greater": pval(asym_ge, n)}
    return out


# ----------------------------------------------------------------------------
# Q5 register
# ----------------------------------------------------------------------------

def register_probe(records, rng):
    lib = set()
    adm = set()
    for rec in records:
        if rec["register"] == "LIBATION":
            lib.update(rec["words"])
        elif rec["register"] == "ADMIN":
            adm.update(rec["words"])
    both = lib & adm
    lib_only = sorted(lib - both)
    adm_only = sorted(adm - both)
    types = lib_only + adm_only
    labels = [1] * len(lib_only) + [0] * len(adm_only)

    def g_stat(labels):
        c_lib = collections.Counter()
        c_adm = collections.Counter()
        for t, l in zip(types, labels):
            for s in signs_of(t):
                (c_lib if l else c_adm)[s] += 1
        n_lib, n_adm = sum(c_lib.values()), sum(c_adm.values())
        tot = n_lib + n_adm
        g = 0.0
        for s in set(c_lib) | set(c_adm):
            row = c_lib[s] + c_adm[s]
            for obs_k, n_k in ((c_lib[s], n_lib), (c_adm[s], n_adm)):
                exp = row * n_k / tot
                if obs_k > 0 and exp > 0:
                    g += 2 * obs_k * math.log(obs_k / exp)
        return g, c_lib, c_adm

    g_obs, c_lib, c_adm = g_stat(labels)
    ge = 0
    s = 0.0
    lab = list(labels)
    for _ in range(N_PERM):
        rng.shuffle(lab)
        g, _, _ = g_stat(lab)
        ge += g >= g_obs
        s += g
    n_lib_signs = sum(c_lib.values())
    enriched = sorted(((x, c_lib[x], c_adm[x]) for x in c_lib if c_lib[x] >= 3),
                      key=lambda r: -(r[1] / n_lib_signs) / ((r[2] + 1) / (sum(c_adm.values()) + 1)))[:8]
    return {"libation_only_types": len(lib_only), "admin_only_types": len(adm_only), "shared_types": len(both),
            "g_obs": g_obs, "null_mean_g": s / N_PERM, "p": pval(ge),
            "libation_enriched_signs": [{"sign": x, "lib": a, "adm": b} for x, a, b in enriched]}


# ----------------------------------------------------------------------------
# main
# ----------------------------------------------------------------------------

def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w("=" * 78)
    w("R692 -- LANGUAGE-TYPOLOGY PROBE BATTERY: SIX NEW WAYS TO ASK ABOUT THE LANGUAGE")
    w("=" * 78)
    w()
    w("CLAIM CEILING: structure and typology only; no value, reading, gloss, or affiliation.")
    w(f"Seed={SEED}; permutations={N_PERM} (label/order) / {N_PERM_SHUFFLE} (within-word shuffle); "
      f"per-probe alpha={ALPHA} (Bonferroni over 6 probes: {0.05 / 6:.4f}); stdlib only.")
    w()
    rng = random.Random(SEED)
    records = load_la_layout()
    lb_lex, lb_names = load_lb()
    la_entry_types = {t for rec in records for t in rec["entries"]}
    la_non_entry_types = {t for rec in records for t in rec["non_entries"]} - la_entry_types
    la_words = [signs_of(t) for rec in records for t in set(rec["words"])]
    la_types_all = sorted({t for rec in records for t in rec["words"]})
    lb_words = sorted(lb_lex)
    lb_word_signs = [signs_of(wd) for wd in lb_words]
    w("CENSUS")
    w(f"  Linear A records={len(records)}; syllabic word types={len(la_types_all)}; entry-word types={len(la_entry_types)}; "
      f"non-entry types={len(la_non_entry_types)}; tablets={sum(1 for r in records if r['support'] == 'Tablet')}")
    w(f"  Linear B word types={len(lb_words)}; name-slot types={len(lb_names & set(lb_words))}")
    w()

    # Q1
    q1_entry = formant_probe(la_entry_types, lb_words, lb_names, random.Random(SEED + 1), "LA entry words")
    q1_non = formant_probe(la_non_entry_types, lb_words, lb_names, random.Random(SEED + 2), "LA non-entry words")
    la_entry_cons = {t for t in la_entry_types if (cv(signs_of(t)[0]) or ("VOWEL", ""))[0] != "VOWEL"}
    q1_robust = formant_probe(la_entry_cons, lb_words, lb_names, random.Random(SEED + 7), "LA entry words, consonant-initial only (robustness)")
    w("Q1  ONOMASTIC FORMANTS SHARED WITH LINEAR B NAMES (share of LA element types found in LB names minus in LB non-names)")
    for q in (q1_entry, q1_non, q1_robust):
        w(f"  {q['label']}: types={q['la_types']} init-elements={q['la_init_elements']} final-elements={q['la_final_elements']}; "
          f"LB words={q['lb_words_used']} (names {q['lb_names_used']})")
        for part in ("initial", "final"):
            r = q[part]
            w(f"    {part:<8} vs names {r['share_vs_names']:.3f} vs non-names {r['share_vs_nonnames']:.3f} "
              f"diff={r['difference']:+.3f} (null {r['null_mean_difference']:+.3f}) p={r['p']:.4f}")
    w(f"  initial formants of LA entry words found ONLY in LB names ({len(q1_entry['exclusive_initial_elements'])}): "
      + ", ".join(q1_entry["exclusive_initial_elements"]))
    w()

    # Q2
    q2 = ordering_probe(records, random.Random(SEED + 3))
    w(f"Q2  PHONOLOGICAL ORDERING OF LIST ENTRIES (tablets with >=4 distinct entries: {q2['tablets']}; adjacent pairs {q2['adjacent_pairs']})")
    for k in ("same_initial_sign", "same_initial_series", "same_initial_vowel", "same_final_sign"):
        r = q2[k]
        w(f"    {k:<22} observed={r['observed']:>4} null={r['null_mean']:7.1f} p={r['p']:.4f}")
    w()

    # Q3/Q4/Q6
    la_sh = shuffle_probes(la_words, random.Random(SEED + 4), "Linear A")
    lb_sh = shuffle_probes(lb_word_signs, random.Random(SEED + 5), "Linear B")
    w("Q3  POSITION-RESTRICTED SIGN INVENTORIES (signs >=5 occ. with >=80% of occurrences word-final / word-initial)")
    for sh in (la_sh, lb_sh):
        fr, ir = sh["final_restricted"], sh["initial_restricted"]
        w(f"  {sh['label']}: words={sh['words']}; final-restricted {fr['observed']} (null {fr['null_mean']:.1f}, p={fr['p_greater']:.4f}) "
          f"= {sh['final_restricted_signs']}; initial-restricted {ir['observed']} (null {ir['null_mean']:.1f}, p={ir['p_greater']:.4f}) "
          f"= {sh['initial_restricted_signs']}")
    w()
    w("Q4  EXACT-SYLLABLE REDUPLICATION vs SAME-ONSET BASELINE (adjacent signs within words; within-word shuffle null)")
    for sh in (la_sh, lb_sh):
        idn, so = sh["identical_adjacent"], sh["same_onset_diff_vowel"]
        w(f"  {sh['label']}: identical {idn['observed']} (null {idn['null_mean']:.1f}; p_greater={idn['p_greater']:.4f}, p_less={idn['p_less']:.4f}); "
          f"same-onset-different-vowel {so['observed']} (null {so['null_mean']:.1f}; p_less={so['p_less']:.4f}); "
          f"identical/same-onset ratio={sh['identical_over_same_onset_ratio']}")
    w()
    # Q5
    q5 = register_probe(records, random.Random(SEED + 6))
    w(f"Q5  REGISTER SUB-INVENTORY (libation-only types {q5['libation_only_types']} vs admin-only {q5['admin_only_types']}; shared {q5['shared_types']})")
    w(f"    G={q5['g_obs']:.1f} null={q5['null_mean_g']:.1f} p={q5['p']:.4f}; libation-enriched signs: "
      + ", ".join(f"{e['sign']}({e['lib']}:{e['adm']})" for e in q5["libation_enriched_signs"]))
    w()
    w("Q6  DIRECTIONAL CONDITIONAL ENTROPY (bits; H(final|penult) - H(initial|second); within-word shuffle null)")
    for sh in (la_sh, lb_sh):
        e = sh["entropy"]
        w(f"  {sh['label']}: H(final|penult)={e['h_final_given_penult']:.3f} H(initial|second)={e['h_initial_given_second']:.3f} "
          f"asymmetry={e['asymmetry_final_minus_initial']:+.3f} (null {e['null_mean_asymmetry']:+.3f}; p_less={e['p_less']:.4f})")
    w()

    # outcomes
    def label(p, n_ok):
        if not n_ok:
            return "UNDERPOWERED"
        return "DETECTED" if p < ALPHA else "NOT_DETECTED"

    outcomes = {
        "Q1_formants_initial": label(q1_entry["initial"]["p"], len(la_entry_types) >= 100),
        "Q1_formants_final": label(q1_entry["final"]["p"], len(la_entry_types) >= 100),
        "Q2_ordering_initial_sign": label(q2["same_initial_sign"]["p"], q2["tablets"] >= 30),
        "Q2_ordering_initial_series": label(q2["same_initial_series"]["p"], q2["tablets"] >= 30),
        "Q3_final_restricted": label(la_sh["final_restricted"]["p_greater"], la_sh["words"] >= 300),
        "Q4_reduplication_excess": label(la_sh["identical_adjacent"]["p_greater"], la_sh["words"] >= 300),
        "Q5_register_subinventory": label(q5["p"], q5["libation_only_types"] >= 25),
        "Q6_final_lower_entropy": label(la_sh["entropy"]["p_less"], la_sh["words"] >= 300),
    }
    detected = [k for k, v in outcomes.items() if v == "DETECTED"]
    w("OUTCOMES (alpha 0.01 per probe; Bonferroni over 6 probes = 0.0017 per test where two tests share a probe)")
    for k, v in outcomes.items():
        w(f"  {k:<28} {v}")
    w()
    w("VERDICT")
    w(f"  DETECTED: {detected if detected else 'none'}")
    w("  Each DETECTED probe is a lead for a full pre-registered round, not a result about the language;")
    w("  each NOT_DETECTED probe closes that door at this corpus size. No value, reading, or affiliation claim.")
    w()
    hashes = {"corpus": r687.sha256(CORPUS), "lb_lexicon": r687.sha256(LB_LEXICON), "lb_names": r687.sha256(LB_NAMES)}
    w("INPUT HASHES")
    for k, v in hashes.items():
        w(f"  {k}: {v}")
    w()
    w("Outputs:")
    for p in (OUT_JSON, OUT_TSV):
        w(f"  {p.relative_to(ROOT).as_posix()}")

    result = {"round": "r692", "seed": SEED, "permutations": N_PERM, "alpha": ALPHA,
              "census": {"la_records": len(records), "la_word_types": len(la_types_all), "la_entry_types": len(la_entry_types),
                         "la_non_entry_types": len(la_non_entry_types), "lb_word_types": len(lb_words),
                         "lb_name_types": len(lb_names & set(lb_words))},
              "q1_entry": q1_entry, "q1_non_entry": q1_non, "q1_robustness_consonant_initial": q1_robust,
              "q2": q2, "q3q4q6_la": la_sh, "q3q4q6_lb": lb_sh, "q5": q5,
              "outcomes": outcomes, "detected": detected, "input_hashes": hashes}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with OUT_TSV.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("probe\toutcome\tp\n")
        ps = {"Q1_formants_initial": q1_entry["initial"]["p"], "Q1_formants_final": q1_entry["final"]["p"],
              "Q2_ordering_initial_sign": q2["same_initial_sign"]["p"], "Q2_ordering_initial_series": q2["same_initial_series"]["p"],
              "Q3_final_restricted": la_sh["final_restricted"]["p_greater"], "Q4_reduplication_excess": la_sh["identical_adjacent"]["p_greater"],
              "Q5_register_subinventory": q5["p"], "Q6_final_lower_entropy": la_sh["entropy"]["p_less"]}
        for k, v in outcomes.items():
            fh.write(f"{k}\t{v}\t{ps[k]:.4f}\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
