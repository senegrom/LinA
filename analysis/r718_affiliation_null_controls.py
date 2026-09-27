"""
R718 -- THE AFFILIATION NULLS, POSITIVE-CONTROLLED (post hoc)
============================================================

Why. The synopsis states two negatives about Linear A's affiliation:
  "Sound correspondences fail the comparative-method regularity test against every candidate family"
  "Swadesh comparison returns no basic-vocabulary matches"
Neither was ever run against a positive control, which R688's rule requires before a negative can be cited. Their
evidence scripts had been removed by R714's purge, because the sentences cite no round number; they are restored here,
as of 21cf43d:
- analysis/swadesh_comparison.py;
- sound_correspondences_test.py;
- sound_correspondence_strict_audit.py;
- comparative_method.py;
- r317_sound_correspondence_cognacy.py.

Method. The same procedures, imported from the restored scripts, run where the answer is known: Linear B (Mycenaean
Greek, in the syllabary Linear A's values come from) against Classical Greek, its documented descendant some 500-800
years later.
  0. Fidelity. Each procedure, re-run on its own Linear A inputs, must reproduce the numbers its results file prints
     (REPORTED). The script stops if one does not.
  1. Swadesh control.
     - 130 Swadesh-207 items in Classical Greek (GREEK_SWADESH) are written in Linear B spelling by rule
       (lb_spelling). The rules are the orthography's own: final consonants dropped; s before a consonant dropped;
       nasals and liquids before a consonant dropped; other clusters written with the following vowel; aspirates, b
       and g written with the plain series; l as r; h dropped. They were written without consulting the lexicon.
     - Matching is exact against the Linear B word forms (data/external/zolden lb_lexicon.tsv + lb2_lexicon.tsv), with
       the original's chance baseline (seeded) and binomial test.
     - The decisive resolution is the original's, 3+ signs; all lengths are reported too.
     - Because the Linear B lexicon is several times the size of Linear A's corpus, the control is repeated
       (SWADESH_THIN draws) on the Linear B tokens thinned at random to Linear A's syllabographic token count.
       Every draw keeps the full lexicon's chance rate, which is conservative.
  2. Correspondence controls. The pool is 64 established Linear B - Classical Greek identifications (LB_GREEK_PAIRS).
     - DRAWS random draws of 17 pairs (the size of sound_correspondences_test's PRIMARY+SECONDARY set) go through
       its systematic-correspondence verdict.
     - DRAWS draws of 24 pairs (r317's size) go through r317's consistency verdict.
     - The whole pool is also run at once.
     - The strict audit rests on hand flags per rule, and comparative_method.py tests attestation, not regularity (its
       verdict is written in advance). Neither is re-run; the control for sound_correspondences_test also covers the
       strict audit's zip alignment and counterexample count.
Verdict per procedure.
  - POWERED if it detects the Linear B - Greek relationship in at least 80 % of draws, UNPOWERED otherwise.
  - Detection:
    - Swadesh: a 3+ sign excess over chance at p < 0.05 on the thinned corpus;
    - sound_correspondences_test: at least one non-trivial systematic correspondence (the original found zero);
    - r317: a PASS.
  - An UNPOWERED negative says nothing about Linear A and is relabelled untested (R688).
Post hoc: designed after the nulls were published. The claim is about the instruments, not about affiliation.
Linear B against Classical Greek is one language 500 years apart, so passing is the least a procedure must do before
its negatives can be read against distant relatives. Standard library only; seeded, deterministic.
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LB_LEXICA = [ROOT / "data" / "external" / "zolden" / "lb_lexicon.tsv",
             ROOT / "data" / "external" / "zolden" / "lb2_lexicon.tsv"]
RESTORED = ["analysis/swadesh_comparison.py", "analysis/sound_correspondences_test.py",
            "analysis/r317_sound_correspondence_cognacy.py"]
OUT_DIR = ROOT / "reports" / "r718"
OUT_JSON = OUT_DIR / "affiliation_null_controls.json"
OUT_RESULTS = ROOT / "analysis" / "r718_affiliation_null_controls_results.txt"
SEED, DRAWS, SWADESH_THIN, POWER_BAR, ALPHA = 718, 2000, 1000, 0.80, 0.05

# what the restored scripts' results files print (analysis/*_results.txt, as of 21cf43d)
REPORTED = {
    "swadesh_all": {"Etruscan": (15, 50), "Lemnian": (1, 5), "Hurrian": (22, 77), "Hittite": (8, 76),
                    "Luwian": (1, 33)},
    "swadesh_3plus": {"Etruscan": (0, 27), "Lemnian": (0, 5), "Hurrian": (0, 29), "Hittite": (0, 60),
                      "Luwian": (0, 28)},
    "swadesh_3plus_chance": 0.0065,
    "sct_correspondences": 21, "sct_nontrivial_systematic": 0,
    "r317": (0.391, 0.600, "FAIL"),
}

# Classical Greek basic vocabulary on the Swadesh-207 numbering of swadesh_comparison.py
GREEK_SWADESH = [
    (1, "ego"), (2, "su"), (4, "hemeis"), (7, "houtos"), (8, "ekeinos"), (11, "tis"), (12, "ti"), (16, "ou"),
    (17, "pas"), (18, "polus"), (22, "heis"), (23, "duo"), (24, "treis"), (25, "tettares"), (26, "pente"),
    (27, "megas"), (28, "makros"), (32, "mikros"), (33, "brachus"), (36, "gune"), (37, "aner"), (38, "anthropos"),
    (39, "pais"), (42, "meter"), (43, "pater"), (44, "zoon"), (45, "ichthus"), (46, "ornis"), (47, "kuon"),
    (48, "phtheir"), (49, "ophis"), (50, "skolex"), (51, "dendron"), (53, "rhabdos"), (54, "karpos"), (55, "sperma"),
    (56, "phullon"), (57, "rhiza"), (58, "phloios"), (59, "anthos"), (60, "poa"), (61, "schoinos"), (62, "derma"),
    (63, "kreas"), (64, "haima"), (65, "osteon"), (66, "stear"), (67, "oion"), (68, "keras"), (69, "oura"),
    (70, "pteron"), (71, "thrix"), (72, "kephale"), (73, "ous"), (74, "ophthalmos"), (75, "rhis"), (76, "stoma"),
    (77, "odous"), (78, "glossa"), (79, "onux"), (80, "pous"), (81, "skelos"), (82, "gonu"), (83, "cheir"),
    (84, "pterux"), (85, "gaster"), (86, "entera"), (87, "trachelos"), (88, "noton"), (89, "mastos"), (90, "kardia"),
    (91, "hepar"), (92, "pino"), (93, "esthio"), (94, "dakno"), (101, "horao"), (102, "akouo"), (103, "oida"),
    (107, "katheudo"), (108, "zao"), (109, "thnesko"), (110, "kteino"), (119, "neo"), (120, "petomai"),
    (121, "baino"), (122, "erchomai"), (123, "keimai"), (124, "kathemai"), (125, "histemi"), (128, "didomi"),
    (140, "lego"), (147, "helios"), (148, "selene"), (149, "aster"), (150, "hudor"), (151, "huetos"),
    (152, "potamos"), (154, "thalassa"), (155, "hals"), (156, "lithos"), (157, "psammos"), (159, "ge"),
    (160, "nephos"), (162, "ouranos"), (163, "anemos"), (164, "chion"), (166, "kapnos"), (167, "pur"),
    (168, "tephra"), (169, "kaio"), (170, "hodos"), (171, "oros"), (172, "eruthros"), (173, "chloros"),
    (174, "xanthos"), (175, "leukos"), (176, "melas"), (177, "nux"), (178, "hemera"), (179, "etos"),
    (180, "thermos"), (181, "psuchros"), (182, "pleres"), (183, "neos"), (184, "palaios"), (185, "agathos"),
    (187, "sapros"), (189, "orthos"), (195, "xeros"), (207, "onoma"),
]

# established Linear B - Classical Greek identifications (Linear B spelling, Classical form, gloss)
LB_GREEK_PAIRS = [
    ("A-KE-RO", "angelos", "messenger"), ("A-NE-MO", "anemos", "wind"), ("A-TO-RO-QO", "anthropos", "man"),
    ("A-KU-RO", "arguros", "silver"), ("A-MO", "harma", "chariot"), ("DI-PA", "depas", "cup"),
    ("DO-E-RO", "doulos", "slave"), ("E-KA-RA", "eschara", "hearth"), ("E-KE-A", "enchea", "spears"),
    ("E-KO-ME-NO", "echomenos", "holding"), ("E-NE-WO", "ennea", "nine"), ("E-RA-WO", "elaion", "olive oil"),
    ("E-RE-PA", "elephas", "ivory"), ("E-RE-TA", "eretai", "rowers"), ("E-RU-TA-RA", "eruthra", "red"),
    ("I-JE-RE-U", "hiereus", "priest"), ("I-QO", "hippos", "horse"), ("KA-KO", "chalkos", "bronze"),
    ("KA-KE-U", "chalkeus", "smith"), ("KA-NA-PE-U", "knapheus", "fuller"), ("KA-RA-TE-RA", "kratera", "mixing bowl"),
    ("KA-RU-KE", "keruki", "herald"), ("KE-RA", "keras", "horn"), ("KE-RA-ME-U", "kerameus", "potter"),
    ("KO-NO", "schoinos", "rush"), ("KO-RI-JA-DO-NO", "koriandron", "coriander"), ("KO-TO-NA", "ktoina", "plot"),
    ("KO-WO", "kouros", "boy"), ("KO-WA", "kore", "girl"), ("KU-MI-NO", "kuminon", "cumin"),
    ("KU-NA-JA", "gunaia", "women's"), ("KU-PA-RO", "kuparon", "cyperus"), ("KU-RU-SO", "chrusos", "gold"),
    ("KU-WA-NO", "kuanos", "blue glass"), ("MA-TE", "meter", "mother"), ("ME-RI", "meli", "honey"),
    ("ME-TA", "meta", "with"), ("MO-RI-WO-DO", "molubdos", "lead"), ("NE-WO", "neos", "new"),
    ("O-NO", "onos", "ass"), ("PA-KA-NA", "phasgana", "swords"), ("PA-TE", "pater", "father"),
    ("PE-MO", "sperma", "seed"), ("PI-JE-RA", "phialai", "bowls"), ("PO-ME", "poimen", "shepherd"),
    ("PO-RO", "polos", "foal"), ("PO-TI-NI-JA", "potnia", "mistress"), ("QA-SI-RE-U", "basileus", "chief"),
    ("QO-U-KO-RO", "boukolos", "cowherd"), ("RA-WA-KE-TA", "lagetas", "leader of the host"),
    ("RE-U-KO", "leukos", "white"), ("RI-NO", "linon", "flax"), ("SE-RI-NO", "selinon", "celery"),
    ("TA-RA-SI-JA", "talasia", "wool allotment"), ("TE-KO-TO-NE", "tektones", "carpenters"), ("TE-O", "theos", "god"),
    ("TI-RI-PO", "tripous", "tripod"), ("TO-PE-ZA", "trapeza", "table"), ("TU-KA-TE", "thugater", "daughter"),
    ("WA-NA-KA", "anax", "king"), ("WO-NO", "oinos", "wine"), ("ZE-U-KE-SI", "zeugesi", "pairs"),
    ("KU-RU-SO-WO-KO", "chrusourgos", "goldsmith"), ("A-PU", "apo", "from"),
]
VOWELS = "aeiou"

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line, flush=True)


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def text_sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


# ----------------------------------------------------------------------------- Greek -> Linear B spelling (by rule)

def greek_phonemes(word: str) -> str:
    s = word.lower()
    for a, b in (("rh", "r"), ("ch", "k"), ("kh", "k"), ("ph", "p"), ("th", "t"), ("x", "ks"), ("b", "p"), ("g", "k"),
                 ("l", "r"), ("y", "u")):
        s = s.replace(a, b)
    s = s[1:] if s.startswith("h") else s
    s = s.replace("h", "")
    s = re.sub(r"(?<=[aeou])i(?=[aeiou])", "j", s)          # intervocalic i is the glide j (palaios -> pa-ra-jo)
    s = re.sub(r"([aeou])i(?![aeiou])", r"\1", s)           # the i of a diphthong before a consonant or at the end
    s = s.replace("ou", "o")
    s = re.sub(r"([^aeiou])\1", r"\1", s)                   # double consonants are written once
    return s


def lb_spelling(greek: str) -> str:
    """Classical Greek in Latin letters -> the Linear B spelling its orthography gives (see the docstring)."""
    s = greek_phonemes(greek)
    sylls, cluster = [], ""
    for ch in s:
        if ch not in VOWELS:
            cluster += ch
            continue
        c = re.sub(r"s(?=[^aeiou])", "", cluster)            # s before a consonant
        c = re.sub(r"[mnr](?=[^aeiou])", "", c)               # nasal / liquid before a consonant
        sylls += [k + ch for k in c[:-1]] + [(c[-1] if c else "") + ch]
        cluster = ""
    return "-".join(x.upper() for x in sylls)                 # a final consonant cluster is not written


def greek_for_segmenter(greek: str) -> str:
    """Greek in the Latin conventions the Etruscan segmenter reads (aspirates as th / ph / ch digraphs)."""
    return greek.lower().replace("kh", "ch").replace("rh", "r").replace("x", "ks").replace("y", "u")


def greek_for_r317(greek: str) -> str:
    return greek.lower().replace("ch", "kh").replace("rh", "r").replace("x", "ks").replace("y", "u")


# ----------------------------------------------------------------------------- data

def lb_word_counts() -> Counter:
    """Linear B word forms -> token count (the larger of the two lexica's counts), in swadesh_comparison's form."""
    wc = Counter()
    for p in LB_LEXICA:
        with p.open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh, delimiter="\t"):
                word = row["word"].strip().lower()
                if not re.fullmatch(r"[a-z][a-z0-9₂₃]*(-[a-z][a-z0-9₂₃]*)*", word):
                    continue
                key = word.upper().replace("₂", "2").replace("₃", "3")
                wc[key] = max(wc[key], int(row["count"] or 1))
    return wc


# ----------------------------------------------------------------------------- the procedures (imported)

def swadesh_slots(sw, entries: list, wc: Counter, min_signs: int) -> tuple:
    """swadesh_comparison.test_swadesh_list restricted to forms of min_signs+ signs: (slots tested, slots with an exact
    corpus hit, the hit forms)."""
    ents = [(sid, word, [f for f in fs if len(f.split("-")) >= min_signs]) for sid, word, fs in entries]
    ents = [e for e in ents if e[2]]
    r = sw.test_swadesh_list("L", ents, wc)
    hits = sorted({v["best_form"] for v in r["per_item"].values() if v["best_exact"]})
    return r["n_items"], r["n_exact"], hits, ents


def swadesh_chance(sw, wc: Counter, forms: list, seed: int) -> float:
    random.seed(seed)
    return sw.chance_baseline(wc, forms, n_trials=2000)["mean_exact_rate"]


def sct_nontrivial(sct, cognates: list) -> tuple:
    """sound_correspondences_test's verdict count: (valid correspondences, non-trivial systematic ones)."""
    cons, vow = sct.tabulate_correspondences([sct.align_pair(c) for c in cognates])
    allc = list(cons.values()) + list(vow.values())
    valid = sum(1 for s in allc if "?" not in s.pair and s.pair[1] != "<coda>")
    return valid, sum(1 for s in allc if s.is_systematic and s.pair != ("0", "0"))


def sct_greek(sct, pairs: list) -> int:
    cognates = [{"id": f"G{i}", "minoan": lb, "etruscan": greek_for_segmenter(gk), "gloss": gl, "tier": "PRIMARY",
                 "arbitrariness": "HIGH"} for i, (lb, gk, gl) in enumerate(pairs)]
    return sct_nontrivial(sct, cognates)[1]


def r317_rates(r317, rows: list) -> tuple:
    """r317's overall metrics: (syllabogram consistency rate, consonant consistency rate, PASS / MIXED / FAIL)."""
    syl = r317.per_letter_consistency(r317.build_correspondence_table(rows))
    t_syl = [v for v in syl.values() if v["consistent"] is not None]
    syl_rate = sum(bool(v["consistent"]) for v in t_syl) / len(t_syl) if t_syl else 0.0
    t_cons = [ctr.most_common(1)[0][1] / sum(ctr.values()) >= 0.70
              for ctr in r317.per_consonant_consistency(rows).values() if sum(ctr.values()) >= 2]
    cons_rate = sum(t_cons) / len(t_cons) if t_cons else 0.0
    verdict = ("PASS" if syl_rate >= 0.7 and cons_rate >= 0.7 else
               "FAIL" if syl_rate < 0.7 and cons_rate < 0.7 else "MIXED")
    return syl_rate, cons_rate, verdict


def r317_greek(r317, pairs: list) -> tuple:
    return r317_rates(r317, [(lb, greek_for_r317(gk), "Greek", gl, "R718", "") for lb, gk, gl in pairs])


# ----------------------------------------------------------------------------- the round

def fidelity(sw, sct, r317) -> dict:
    """Re-run each procedure on its own Linear A inputs; stop unless the printed numbers come back."""
    _, la_wc, _ = sw.build_corpus_indices(sw.load_corpus())
    lists = {"Etruscan": sw.ETRUSCAN_SWADESH, "Lemnian": sw.LEMNIAN_SWADESH, "Hurrian": sw.HURRIAN_SWADESH,
             "Hittite": sw.HITTITE_SWADESH, "Luwian": sw.LUWIAN_SWADESH}
    out = {"all": {}, "3plus": {}}
    for name, ents in lists.items():
        n, k, _, _ = swadesh_slots(sw, ents, la_wc, 1)
        out["all"][name] = (k, n)
        n3, k3, _, _ = swadesh_slots(sw, ents, la_wc, 3)
        out["3plus"][name] = (k3, n3)
    assert out["all"] == REPORTED["swadesh_all"], out["all"]
    assert out["3plus"] == REPORTED["swadesh_3plus"], out["3plus"]
    multi = [f for ents in lists.values() for _, _, fs in ents for f in fs if len(f.split("-")) >= 3]
    out["3plus_chance"] = swadesh_chance(sw, la_wc, multi, SEED)
    n3 = sum(v[1] for v in out["3plus"].values())
    out["3plus_p_zero"] = (1 - out["3plus_chance"]) ** n3
    ps = [c for c in sct.COGNATE_PAIRS if c["tier"] in ("PRIMARY", "SECONDARY")]
    out["sct_pairs"] = len(ps)
    out["sct_valid"], out["sct_nontrivial"] = sct_nontrivial(sct, ps)
    assert (out["sct_valid"], out["sct_nontrivial"]) == (REPORTED["sct_correspondences"],
                                                         REPORTED["sct_nontrivial_systematic"])
    out["r317_pairs"] = len(r317.COGNATES)
    out["r317"] = r317_rates(r317, list(r317.COGNATES))
    assert (round(out["r317"][0], 3), round(out["r317"][1], 3), out["r317"][2]) == REPORTED["r317"], out["r317"]
    out["la_tokens"] = sum(la_wc.values())
    out["la_forms"] = len(la_wc)
    return out


def swadesh_control(sw, rng: random.Random, la_tokens: int) -> dict:
    lb_wc = lb_word_counts()
    entries = [(sid, gk, [lb_spelling(gk)]) for sid, gk in GREEK_SWADESH]
    res = {"lb_forms": len(lb_wc), "lb_tokens": sum(lb_wc.values()),
           "spellings": {gk: lb_spelling(gk) for _, gk in GREEK_SWADESH}}
    for label, k in (("all", 1), ("3plus", 3)):
        n, hits, forms, ents = swadesh_slots(sw, entries, lb_wc, k)
        rate = swadesh_chance(sw, lb_wc, [f for e in ents for f in e[2]], SEED + k)
        res[label] = {"slots": n, "hits": hits, "hit_forms": forms, "chance_rate": rate, "expected": n * rate,
                      "p": sw.binomial_p_value(hits, n, rate)}
    # Linear A-sized corpora: thin the Linear B tokens to Linear A's syllabographic token count
    q = la_tokens / res["lb_tokens"]
    r3 = res["3plus"]
    slot_forms = {sid: [f for f in fs if len(f.split("-")) >= 3] for sid, _, fs in entries}
    slot_counts = [[lb_wc.get(f, 0) for f in fs] for fs in slot_forms.values() if fs]
    thin_hits, detected = [], 0
    for _ in range(SWADESH_THIN):
        k = sum(1 for counts in slot_counts if any(c and rng.random() < 1 - (1 - q) ** c for c in counts))
        thin_hits.append(k)
        detected += sw.binomial_p_value(k, r3["slots"], r3["chance_rate"]) < ALPHA
    res["thinned"] = {"retention": q, "draws": SWADESH_THIN, "hits": dict(sorted(Counter(thin_hits).items())),
                      "detection_rate": detected / SWADESH_THIN}
    return res


def compute() -> dict:
    """The whole round; returns the report (JSON-shaped) without writing it."""
    sw = _load("r718_swadesh", RESTORED[0])
    sct = _load("r718_sct", RESTORED[1])
    r317 = _load("r718_r317", RESTORED[2])
    rng = random.Random(SEED)
    w("=" * 78)
    w("R718 -- THE AFFILIATION NULLS, POSITIVE-CONTROLLED (post hoc)")
    w("=" * 78)
    w()
    fid = fidelity(sw, sct, r317)
    w("0. FIDELITY: the restored procedures on their own Linear A inputs reproduce their printed numbers")
    w("   Swadesh, exact hits at all lengths: " + ", ".join(f"{k} {v[0]}/{v[1]}" for k, v in fid["all"].items()))
    n3 = sum(v[1] for v in fid["3plus"].values())
    w(f"   Swadesh, 3+ signs: 0/{n3} slots hit; chance rate {fid['3plus_chance']:.3%} (printed 0.650 %), so "
      f"{n3 * fid['3plus_chance']:.2f} hits are expected by chance and P(0 hits | chance alone) = "
      f"{fid['3plus_p_zero']:.2f}")
    w(f"   sound_correspondences_test ({fid['sct_pairs']} PRIMARY+SECONDARY pairs): {fid['sct_valid']} "
      f"correspondences, {fid['sct_nontrivial']} non-trivial systematic")
    w(f"   r317 ({fid['r317_pairs']} pairs): syllabogram {fid['r317'][0]:.1%}, consonant {fid['r317'][1]:.1%}, "
      f"{fid['r317'][2]}")
    w(f"   Linear A corpus as the Swadesh test reads it: {fid['la_forms']} syllabographic word forms, "
      f"{fid['la_tokens']} tokens")
    w()
    swc = swadesh_control(sw, rng, fid["la_tokens"])
    w(f"1. SWADESH CONTROL: {len(GREEK_SWADESH)} Classical Greek items spelled in Linear B by rule, against "
      f"{swc['lb_forms']} Linear B word forms ({swc['lb_tokens']} tokens)")
    for label in ("all", "3plus"):
        r = swc[label]
        w(f"   {'all lengths' if label == 'all' else '3+ signs':<11}: {r['hits']}/{r['slots']} slots hit; chance "
          f"rate {r['chance_rate']:.3%} (expected {r['expected']:.2f}); one-sided binomial p = {r['p']:.2g}")
        w(f"   {'':<11}  hit forms: {', '.join(r['hit_forms'])}")
    t = swc["thinned"]
    w(f"   thinned to Linear A's size (keep {t['retention']:.1%} of tokens, {t['draws']} draws): 3+ sign hits "
      + ", ".join(f"{k}: {v / t['draws']:.1%}" for k, v in t["hits"].items())
      + f"; p < {ALPHA} in {t['detection_rate']:.1%}")
    w()
    pool = list(LB_GREEK_PAIRS)
    sct_draws = [sct_greek(sct, rng.sample(pool, fid["sct_pairs"])) for _ in range(DRAWS)]
    r317_draws = [r317_greek(r317, rng.sample(pool, fid["r317_pairs"])) for _ in range(DRAWS)]
    sct_full, r317_full = sct_greek(sct, pool), r317_greek(r317, pool)
    sct_detect = sum(1 for d in sct_draws if d >= 1) / DRAWS
    r317_pass = sum(1 for d in r317_draws if d[2] == "PASS") / DRAWS
    w(f"2. CORRESPONDENCE CONTROLS: {len(pool)} Linear B - Classical Greek identifications")
    dist = Counter(min(d, 5) for d in sct_draws)
    w(f"   sound_correspondences_test, {fid['sct_pairs']}-pair draws: non-trivial systematic correspondences "
      + ", ".join(f"{k}{'+' if k == 5 else ''}: {dist[k] / DRAWS:.1%}" for k in sorted(dist))
      + f"; at least one in {sct_detect:.1%}; whole pool: {sct_full}")
    vd = Counter(d[2] for d in r317_draws)
    mean_syl = sum(d[0] for d in r317_draws) / DRAWS
    mean_cons = sum(d[1] for d in r317_draws) / DRAWS
    w(f"   r317, {fid['r317_pairs']}-pair draws: " + ", ".join(f"{k} {v / DRAWS:.1%}" for k, v in sorted(vd.items()))
      + f" (mean rates {mean_syl:.1%} / {mean_cons:.1%}); whole pool: {r317_full[2]} "
        f"({r317_full[0]:.1%} / {r317_full[1]:.1%})")
    w()
    # what each Linear A outcome can still exclude: how often a relationship as close as Linear B - Classical Greek
    # would give an outcome as empty as Linear A's
    h = sum(k * v for k, v in t["hits"].items()) / t["draws"] / swc["3plus"]["slots"]
    sw_p0 = {name: (1 - h) ** n for name, (_, n) in fid["3plus"].items()}
    sct_p0 = dist[0] / DRAWS
    la_syl, la_cons, _ = fid["r317"]
    r317_p = sum(1 for d in r317_draws if d[0] <= la_syl and d[1] <= la_cons) / DRAWS
    r317_fail = vd.get("FAIL", 0) / DRAWS
    w("3. WHAT THE LINEAR A OUTCOMES STILL EXCLUDE: the chance that a relationship as close as Linear B - Classical "
      "Greek gives an outcome as empty as Linear A's")
    w(f"   Swadesh 3+ signs, 0 hits (per-slot hit rate {h:.1%} on Linear A-sized corpora): "
      + ", ".join(f"{k} {v:.1%}" for k, v in sw_p0.items()))
    w(f"   sound_correspondences_test, 0 non-trivial systematic: {sct_p0:.1%} (the most common outcome)")
    w(f"   r317, FAIL at {la_syl:.1%} / {la_cons:.1%}: FAIL in {r317_fail:.1%} of draws; rates at or below both "
      f"Linear A's in {r317_p:.1%}")
    w()
    verdicts = {"swadesh_3plus": "POWERED" if t["detection_rate"] >= POWER_BAR else "UNPOWERED",
                "sound_correspondences_test": "POWERED" if sct_detect >= POWER_BAR else "UNPOWERED",
                "r317": "POWERED" if r317_pass >= POWER_BAR else "UNPOWERED"}
    w(f"VERDICT (POWERED = the known relationship detected in >= {POWER_BAR:.0%} of draws):")
    for k, v in verdicts.items():
        w(f"   {k}: {v}")
    result = {"round": "r718", "post_hoc": True, "seed": SEED, "draws": DRAWS, "swadesh_thin_draws": SWADESH_THIN,
              "power_bar": POWER_BAR, "alpha": ALPHA, "reported": REPORTED,
              "fidelity": {k: v for k, v in fid.items()},
              "swadesh_control": swc,
              "sct_draws": {str(k): v for k, v in sorted(Counter(sct_draws).items())}, "sct_detect_rate": sct_detect,
              "sct_full_pool": sct_full,
              "r317_draws": dict(sorted(vd.items())), "r317_pass_rate": r317_pass,
              "r317_mean_rates": [mean_syl, mean_cons], "r317_full_pool": list(r317_full),
              "excludes": {"swadesh_slot_hit_rate_thinned": h, "swadesh_p_zero_if_as_close": sw_p0,
                           "sct_p_zero_if_as_close": sct_p0, "r317_p_fail_if_as_close": r317_fail,
                           "r317_p_as_irregular_if_as_close": r317_p},
              "verdicts": verdicts,
              "input_hashes": {str(p.relative_to(ROOT)).replace("\\", "/"): text_sha(p)
                               for p in [*LB_LEXICA, *(ROOT / r for r in RESTORED)]}}
    return json.loads(json.dumps(result, ensure_ascii=False))


def main() -> dict:
    result = compute()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
