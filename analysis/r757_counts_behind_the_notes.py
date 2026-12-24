"""
R757 -- THE COUNTS BEHIND THE NOTES IN THE OLDER DOCUMENTS (post hoc)
=====================================================================

Why. On 2026-12-24, after a review of the whole project, the older documents were corrected: the long paper
(PAPER_admin_system.md), the pages at the top of the repository, the documents of August 2026 in docs/. Some of the
corrections give numbers that no round had made and that the short paper does not need. This script makes them from the
files of the repository, so that they can be made again. Nothing here tests a claim, and no reading follows.

1. animals(): the whole numbers that stand directly after the sign of an animal, told by the glyph and not by the label
   (R479 had looked for the Latin names, which the digital text does not use for sheep and pigs). A sign beside a break
   counts; a compound of such a sign is counted by itself.
2. formula(): the records that hold a main word of the libation formula, by the kind of object and by find place.
3. roundels(): what stands on the roundels of Khania that have a text.
4. scales(): the sign *118, which is Linear B's talent: alone and in words; and on how many of the tablets that have it
   alone stands the sign for wool (*559) or for cloth (TELA), which are few. Seen before it was counted.
5. clean_core(): what the corrected corpus leaves of the 93 "clean" tokens of R646 and R655, and how many of them the
   digital text itself marks as broken, in its field of glyphs, where R646 did not look.
6. cut_fractions(): the fractions that the semantic-frame editions (R665 to R684) cut into two whole numbers: the
   pattern of R665, read from its script, on the text from which the editions are built.
7. review_rows(): what R677's 157 "substitutions" are, by R679's own table.
8. usable_words(): in how many usable words each of the signs stands that R669 tried; its rule asks for 16.
9. written_alike(): the whole words of three signs or more that both scripts write alike on the corrected corpus; which
   of them stand in the slots of names, and by which rules of the lists; and how many are like names of places by R644's
   rule, against the same among all words of Linear B that can be written in R644's signs (R683's pool).
10. first_words(): on how many roundels and on how many other records the first word begins with A-, by R633's reader.
11. offices_by_r547(): R547's comparison of the words of account outside Haghia Triada, in its own pool of documents and
   its bands of damage, on the corrected corpus, with the marks of a break taken off these words. (R712 and R745 asked
   for the exact words and did not see one beside a break.)
12. terminal_je(): the whole words that end in -JE, how many have a number after them, and how probable it is that none
   of so many words has one.
13. nodules(): the nodules with a text, and those with one of the six common signs alone, by find place.
14. kinds_of_signs(): the different signs and words of the paper's table (without the numbers) by R747's four kinds.

Usage: r757_counts_behind_the_notes.py     (standard library; some seconds)
"""
from __future__ import annotations

import collections
import csv
import importlib.util
import json
import re
import sys
import unicodedata
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
BASELINE = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
LINEAR_B = ROOT / "data" / "external" / "zolden"
OUT_JSON = ROOT / "reports" / "r757" / "counts_behind_the_notes.json"
OUT_RESULTS = ROOT / "analysis" / "r757_counts_behind_the_notes_results.txt"
LOST = "\U0001076b"                                                 # the mark of a lost sign among the glyphs
SUBSCRIPT = str.maketrans("₂₃₄", "234")
KIND = {"AB021": "sheep", "AB022": "goats", "AB023": "cattle", "AB085": "pigs"}
COMPOUND = {"A512": "sheep", "A513": "goats"}                       # QI+SI, CAPm+KU
FORMULA = re.compile(r"TA-I-\*301|^\]?I-\*301-WA|TA-NA-I-\*301|\*301-WA-[JE]|SA-SA-RA|JA-SA-SA|U-NA-(KA|RU)-NA|"
                     r"U-NA-KA|I-PI-NA|SI-RU-TE")
CLAY = {"Tablet", "Nodule", "Roundel", "Sealing"}
ACCOUNT = {"KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA₂"}
FIRST_RULES = {"N1", "N1b", "N2", "N3", "N4", "N5"}


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def names(glyphs: str) -> list:
    """The catalogue names of the signs, without the marks of lost ones."""
    return [unicodedata.name(x, "?").replace("LINEAR A SIGN ", "") for x in glyphs if x != LOST]


def tokens(rec: dict) -> list:
    return list(zip(rec["transliteratedWords"], rec["words"]))


def table(name: str) -> list:
    with (ROOT / name).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def tail(found: int, special: int, drawn: int, among: int) -> float:
    """The probability of `found` special ones or more among `drawn` of `among`."""
    return sum(comb(special, i) * comb(among - special, drawn - i)
               for i in range(found, min(special, drawn) + 1)) / comb(among, drawn)


def animals(layer: dict) -> dict:
    alone, compound, by_sex, zakros = (collections.Counter() for _ in range(4))
    for rid, rec in layer.items():
        toks = tokens(rec)
        for (label, glyphs), (after, _) in zip(toks, toks[1:]):
            signs = names(glyphs)
            if len(signs) != 1 or not re.fullmatch(r"\d+", after):
                continue
            sign, sex = (re.fullmatch(r"([A-Z]+\d+)([FM]?)", signs[0]) or re.fullmatch("()()", "")).groups()
            if sign in KIND:
                alone[KIND[sign]] += int(after)
                by_sex[KIND[sign], {"F": "female", "M": "male", "": "not marked"}[sex]] += int(after)
                if rec["site"] == "Zakros":
                    zakros[rid] += int(after)
            elif sign in COMPOUND:
                compound[f"{rid} {label}", COMPOUND[sign]] += int(after)
    return {"after_the_sign": dict(alone), "by_sex": {" ".join(k): n for k, n in by_sex.items()},
            "after_a_compound": {" ".join(k): n for k, n in compound.items()}, "at_zakros": dict(zakros)}


def formula(layer: dict) -> dict:
    here = {rid: rec for rid, rec in layer.items() if rec["support"] not in CLAY
            and any(FORMULA.search(t) for t, _ in tokens(rec))}
    with_text = [rid for rid, rec in layer.items() if rec["support"] not in CLAY
                 and any(t not in ("\n", LOST) for t, _ in tokens(rec))]
    return {"records_that_are_no_tablet_or_sealing": len(with_text), "with_a_main_word": len(here),
            "find_places": dict(collections.Counter(rec["site"] for rec in here.values()).most_common())}


def roundels(layer: dict) -> dict:
    kinds, texts = collections.Counter(), 0
    khania = [rec for rec in layer.values() if rec["support"] == "Roundel" and rec["site"] == "Khania"]
    for rec in khania:
        text = [t for t, _ in tokens(rec) if t not in ("\n", LOST, "\U00010101")]
        texts += bool(text)
        if text:
            line = " ".join(text)
            kinds["vessel" if re.search(r"-?VA?S\b", line) else "person" if "VIR" in line else
                  "animal" if re.search(r"(^| )\]?(QI|CAP|\*2[123][FM])\[?( |$)", line) else
                  "helmet" if "GAL" in line else
                  "goods" if re.search(r"GRA|OLE|OLIV|VIN|CYP|(^| )NI( |$)", line) else "another sign"] += 1
    return {"roundels_of_khania": len(khania), "with_a_text": texts, "what_stands_on_them": dict(kinds)}


def scales(layer: dict) -> dict:
    lone, bound, tablets = [], 0, collections.defaultdict(list)
    for rid, rec in layer.items():
        toks = tokens(rec)
        if rec["support"] == "Tablet" and any(t not in ("\n", LOST, "\U00010101") for t, _ in toks):
            tablets[re.sub(r"(?<=\d)[a-d]$", "", rid)] += [t.strip("[]") for t, _ in toks]
        for i, (label, glyphs) in enumerate(toks):
            signs = names(glyphs)
            if signs == ["AB118"]:
                lone.append([rid, i + 1 < len(toks) and bool(re.match(r"\d", toks[i + 1][0]))])
            else:
                bound += "AB118" in signs
    with_it = {k for k, ts in tablets.items() if "*118" in ts}
    cloth = {k for k, ts in tablets.items() if any(re.search(r"(^|\+)\*559($|\+)", t) or "TELA" in t for t in ts)}
    return {"alone": len(lone), "alone_at": [r for r, _ in lone], "before_a_number": sum(n for _, n in lone),
            "in_words_or_compounds": bound, "tablets_with_text": len(tablets), "tablets_with_it_alone": sorted(with_it),
            "tablets_with_wool_or_cloth": sorted(cloth), "both": sorted(with_it & cloth),
            "p": tail(len(with_it & cloth), len(cloth), len(with_it), len(tablets))}


def clean_core(layer: dict, baseline: dict) -> dict:
    items = json.loads((ROOT / "reports" / "r655" / "clean_core.json").read_text(encoding="utf-8"))["tokens"]
    norm = lambda t: t.translate(SUBSCRIPT)
    out, broken_already, whole, changed = collections.Counter(), 0, 0, []
    for item in items:
        rid, want = item["record"], norm(item["token"])
        broken_already += any(LOST in g for t, g in tokens(baseline[rid]) if norm(t) == want)
        now = [(norm(t), g) for t, g in tokens(layer[rid]) if t != "\n"]
        loose = re.compile(r"(\[\?\]-)*\]?" + re.escape(want) + r"\[?(-\[\?\])*")
        state = ("gone" if not now else "the same" if want in [t for t, _ in now] else
                 "broken" if any(loose.fullmatch(t) for t, _ in now) else "read otherwise")
        out[state] += 1
        whole += state == "the same" and not any(LOST in g for t, g in now if t == want)
        if state in ("gone", "read otherwise"):
            changed.append(f"{rid} {item['token']}")
    return {"tokens": len(items), "in_the_corrected_corpus": dict(out), "gone_or_read_otherwise": changed,
            "the_same_and_whole": whole, "marked_as_broken_in_the_uncorrected_glyphs": broken_already}


def cut_fractions() -> dict:
    source = (ROOT / "analysis" / "r665_semantic_frame_edition.py").read_text(encoding="utf-8").replace("\r\n", "\n")
    start = source.index("_NUMBER_RE = re.compile(")
    space: dict = {"re": re}
    exec(source[start:source.index("\n)\n", start) + 3], space)
    text = json.loads((ROOT / "data" / "interpretive" / "r653_interpretive_records.json").read_text(encoding="utf-8"))
    out = collections.Counter()
    for rec in text["records"]:
        for line in rec["lines"]:
            shown = re.sub(r"\{[^{}]*\}|\[\[[^\]]*\]\]", lambda m: " " * len(m.group(0)), line["old"])
            spans = [m.span() for m in space["_NUMBER_RE"].finditer(shown)]
            for m in re.finditer(r"(?<![\w/])\d+/\d+(?![\w/])", shown):
                out["whole" if any(a <= m.start() and m.end() <= b for a, b in spans) else "cut_in_two"] += 1
    return {"fractions": sum(out.values()), **out}


def review_rows() -> dict:
    kinds = collections.Counter(r["nuisance_class"] for r in table("reports/r679/transcription_review_queue.tsv"))
    marks, codes = kinds["UNCERTAINTY_COVERAGE_ONLY"], kinds["ALIAS_ONLY"] + kinds["ALIAS_AND_UNCERTAINTY_COVERAGE"]
    divided, other = kinds["NOT_APPLICABLE_BOUNDARY"], kinds["RESIDUAL"]
    r677 = json.loads((ROOT / "reports" / "r677" / "cross_witness_structural_invariance.json").read_text(
        encoding="utf-8"))["primary_tri_witness_structural_token_test"]
    outcome, slots = r677["tri_strata"], r677["rows"]
    agree = outcome["EXACT"] + outcome["BOUNDARY_ONLY"]
    if sum(kinds.values()) != outcome["SUBSTITUTION"] or marks + codes + divided + other != outcome["SUBSTITUTION"]:
        raise SystemExit("R757: R679's table does not hold R677's substitutions")
    return {"substitutions": outcome["SUBSTITUTION"], "marks_of_doubt": marks, "codes_not_in_our_table": codes,
            "word_divisions": divided, "other_signs": other, "slots": slots, "agree_by_r677": agree,
            "agree_without_the_first_three": agree + marks + codes + divided,
            "pct": [round(100 * n / slots, 1) for n in (agree, agree + marks + codes + divided)]}


def usable_words() -> dict:
    rows = [r for r in table("reports/r669/numbered_sign_masked_recovery.tsv") if r["eligible"] == "1"]
    n = {r["sign"]: int(r["clean_contexts"]) for r in rows}
    return {"signs": len(n), "with_16_or_more": sorted(s for s, k in n.items() if k >= 16),
            "the_others": [min(k for k in n.values() if k < 16), max(k for k in n.values() if k < 16)],
            "words": dict(sorted(n.items(), key=lambda x: -x[1]))}


def linear_b() -> tuple:
    """R644's lists: all words, the words in slots of names with their rules by list, and its rule for places."""
    lex = [{r["word"].strip(): r for r in table(f"data/external/zolden/{s}_lexicon.tsv")} for s in ("lb", "lb2")]
    slots = [{r["word"].strip(): set(r["slots"].split(",")) for r in table(f"data/external/zolden/{s}_name_slots.tsv")}
             for s in ("lb", "lb2")]
    named, words = set(slots[0]) | set(slots[1]), set(lex[0]) | set(lex[1])
    series = {w for w, r in lex[0].items()
              if len({s.strip() for s in (r.get("series") or "").split(",") if s.strip().startswith("KN D")}) >= 3}
    place = lambda w: w in words - named and (w in series or any(w + e in named for e in ("-jo", "-ja", "-jo-jo", "-pi",
                                                                                            "-de")))
    return words, slots, named, place


def written_alike(layer: dict, baseline: dict) -> dict:
    words, slots, named, place = linear_b()
    whole = re.compile(r"[A-Z]{1,2}[₂₃₄]?(-[A-Z]{1,2}[₂₃₄]?){2,}")
    lower = lambda t: t.translate(SUBSCRIPT).lower()
    here = {t for rec in layer.values() for t, g in tokens(rec) if whole.fullmatch(t) and LOST not in g}
    both = sorted(t for t in here if lower(t) in words)
    # R683's pool: Linear B's words of three signs or more that can be written in the signs of R644's words
    old = {t for rec in baseline.values() for t, _ in tokens(rec) if whole.fullmatch(t)}
    signs = {s for t in old for s in lower(t).split("-")}
    pool = [w for w in words if w.count("-") >= 2 and set(w.split("-")) <= signs]
    places = [t for t in both if place(lower(t))]
    like_names = [t for t in both if lower(t) in named]
    first = [t for t in like_names if any(slots[i].get(lower(t), set()) & FIRST_RULES for i in (0, 1))]
    special = sum(map(place, pool))
    return {"words": both, "places": places, "in_slots_of_names": like_names, "of_these_by_the_first_rules": first,
            "r644s_words_and_signs": [len(old), len(signs)], "words_of_linear_b_compared": len(pool),
            "place_like_among_them": special, "p_of_so_many_places": round(tail(len(places), special, len(both),
                                                                               len(pool)), 4)}


def first_words() -> dict:
    """R633's own reader on the uncorrected corpus."""
    r633 = _load("r757_r633", "analysis/r633_wola_named_hypotheses.py")
    out = {"roundels": [0, 0], "other_records": [0, 0]}
    for doc in r633.load_documents()[0]:
        words = r633.extract_words(doc.text)
        if words:
            key = "roundels" if "roundel" in doc.support.lower() else "other_records"
            out[key][0] += words[0].startswith("A-")
            out[key][1] += 1
    (a, n), (b, m) = out["roundels"], out["other_records"]
    return {**out, "p_of_as_many_or_more_on_roundels": round(tail(a, a + b, n, n + m), 3)}


def offices_by_r547(layer: dict) -> dict:
    r747 = _load("r757_r747", "analysis/r747_headline_claims_reread.py")
    r547 = r747._load("r757_r547", "analysis/r547_damage_survivorship_audit.py")
    spelled = {w.translate(SUBSCRIPT) for w in ACCOUNT}
    out = {}
    for how, clean in (("exact_words", False), ("marks_of_a_break_taken_off", True)):
        pool = []
        for rid, rec in layer.items():
            zakros = r547.is_za_tablet(rid, rec)
            if not (zakros or any(x in (rec.get("support") or "") for x in ("Tablet", "Lames"))):
                continue
            if not zakros and not any(rid.upper().startswith(p) for p in r547.ADMIN_PREFIXES):
                continue
            words = [t.strip("[]") if clean and t.strip("[]") in ACCOUNT else t for t in rec["transliteratedWords"]]
            if any(r547.parse_quantity(line)[1] for line in r547.split_lines(words)):
                pool.append((r547.is_ht(rec), r547.census_doc(rid, rec)["band"],
                             any(r547.norm_a(t).strip() in spelled for t in words)))
        rate = {}
        for band in r547.BAND_ORDER:
            there = [w for ht, b, w in pool if ht and b == band]
            rate[band] = sum(there) / max(1, len(there))
        elsewhere = [(b, w) for ht, b, w in pool if not ht]
        out[how] = {"haghia_triada": [sum(w for ht, _, w in pool if ht), sum(ht for ht, _, _ in pool)],
                    "elsewhere": [sum(w for _, w in elsewhere), len(elsewhere)],
                    "expected_elsewhere": round(sum(rate[b] for b, _ in elsewhere), 1)}
    return out


def terminal_je(layer: dict) -> dict:
    whole = re.compile(r"([A-Z]{1,2}[₂₃₄]?|\*\d+[A-Z]*)(-([A-Z]{1,2}[₂₃₄]?|\*\d+[A-Z]*))+")
    counted, others, found = 0, 0, []
    for rid, rec in layer.items():
        toks = tokens(rec) + [("", "")]
        for (t, g), (after, _) in zip(toks, toks[1:]):
            if whole.fullmatch(t) and LOST not in g:
                number = bool(re.match(r"\d", after))
                counted, others = counted + number, others + (not number)
                if t.endswith("-JE"):
                    found.append([rid, t, number])
    n = len(found)
    return {"words": found, "all_whole_words": counted + others, "of_these_before_a_number": counted,
            "p_that_none_has_a_number": round(comb(others, n) / comb(counted + others, n), 3)}


def nodules(layer: dict, legible) -> dict:
    """{place: [nodules with a text, those with one of the six signs alone]}; `legible` is R750's rule."""
    out = collections.defaultdict(lambda: [0, 0])
    for rec in layer.values():
        text = [t for t, _ in tokens(rec) if t not in ("\n", "\U00010101") and legible(t)]
        if rec["support"] == "Nodule" and text:
            out[rec["site"]][0] += 1
            out[rec["site"]][1] += len(text) == 1 and text[0].strip("[]") in {"KU", "KA", "SI", "RO", "ZE", "*301"}
    return dict(sorted(out.items(), key=lambda x: -x[1][0]))


def kinds_of_signs(layer: dict, r750) -> dict:
    """R747's kinds, with the words that later rounds moved (R750's LATER), without what stands beside a break or holds
    a lost sign, as in the paper's table."""
    r747 = r750.r747
    r490 = r747._load("r757_r490", "analysis/r490_decipherment_scorecard.py")
    shown, tiers = r750.prepared(layer, r490, accounts=False, breaks=True), r747.tiers(layer, r490)
    plain, kinds = r747.plain_words(tiers, r490), collections.defaultdict(set)
    for rid, i, t in tiers["slots"]:
        now = shown[rid]["transliteratedWords"][i]
        if not r490.is_numeral(now) and not r747.damaged(now):
            kind = tiers["tier"][t][0]
            later = kind == "OPAQUE" and (r490.norm(t) in r750.LATER or t in r750.SIX)
            kinds["plain words" if t in plain else "assigned to a class" if later or kind == "FUNCTION" else
                  "read" if kind == "READ" else "opaque"].add(t)
    return {"different": len(set().union(*kinds.values())), **{k: len(v) for k, v in sorted(kinds.items())}}


def build() -> dict:
    layer, baseline = (json.loads(p.read_text(encoding="utf-8")) for p in (CURRENT, BASELINE))
    r750 = _load("r757_r750", "analysis/r750_short_paper_numbers.py")
    return {"round": "r757", "post_hoc": True, "animals": animals(layer), "formula": formula(layer),
            "roundels": roundels(layer), "scales": scales(layer), "clean_core": clean_core(layer, baseline),
            "cut_fractions": cut_fractions(), "review_rows": review_rows(), "usable_words": usable_words(),
            "written_alike": written_alike(layer, baseline), "first_words": first_words(),
            "offices_by_r547": offices_by_r547(layer), "terminal_je": terminal_je(layer),
            "nodules": nodules(layer, r750.legible), "kinds_of_signs": kinds_of_signs(layer, r750)}


def text(d: dict) -> str:
    out = ["R757 -- THE COUNTS BEHIND THE NOTES IN THE OLDER DOCUMENTS (post hoc)", ""]
    for part, values in d.items():
        if isinstance(values, dict):
            out.append(part.upper().replace("_", " "))
            out += [f"   {k}: {json.dumps(v, ensure_ascii=False)}" for k, v in values.items()] + [""]
    return "\n".join(out)


def main() -> None:
    d = build()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text(text(d), encoding="utf-8", newline="\n")
    print(text(d))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
