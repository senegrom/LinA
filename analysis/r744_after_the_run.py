"""
R744 -- AFTER THE REGISTERED RUN (post hoc: nothing here was registered, and nothing here has a weight)
=======================================================================================================

The registered run (analysis/r744_commodity_mix_by_date.py; its report and results text are committed as it wrote
them) ends DIFFERENCE_CONFOUNDED. This script was written after that verdict was read, and rewritten after an
independent review of its first form. It says WHAT the registered calls rest on, so that the documents can cite a
committed output for each statement. It changes nothing in the verdict, which is the registered one.

PART A lists and counts; it tests nothing.
(a) The sign that carries the call on the whole stratum, looked for in two ways in every record of the layer, on any
    support: by its NAME (every token that holds HIDE, the site's name for the numbered sign *180; and every token
    '180', with its class in R458's reader: a numeral is a quantity) and by its GLYPH (the five code points that the
    site's list of signs names with HIDE or *180, in the fields `words`, `parsedInscription` and `transcription`). So
    that the question "is the sign written otherwise somewhere?" has an answer from the layer.
(b) The early documents with a commodity token: each token that the registered reader names, as the layer writes it,
    with the class it counts for and its features: whether it holds a '[' (the feature that the registered margin
    counts and calls "written with a lost element": an ERRATUM, since the '[?]' of HIDE+[?] and VIR+[?] is part of
    the site's name of the plain sign, R736 and R738), whether it holds '+[ ]' (a lost element, as the layer writes
    one), whether it is a group of signs joined by hyphens, and whether the sign is the first element of a complex
    sign with a glyph of its own. A token counts by its first element (R458's rule).
(c) The cells of the registered statistic in each of the two find-spot leave-outs: which classes stand by
    themselves, what the one pooled cell holds, and the late singletons by site and class.
(d) Documents, not tokens: how many documents with a commodity token count a token for the sign, by stratum; where
    the sign falls by the other cut (MM II early; MM III and LM I late), which the registration calls as defensible
    as the registered one; and the early stratum of each registered arm, with the tokens that are left of it when
    a find spot is left out (an arm is one test: the rule's leave-outs were not registered for it).
(e) The planted nulls at the real sizes of the registered report, by the donor of the largest document, with the
    tokens of each of the three donors.
(f) The dating table: how many records have a period and a find spot, and from which source.

PART B counts tests exactly (every arrangement of the early label within the registered bins; no random draw). The
thirteen registered tests again: the test on the whole stratum and its twelve leave-outs, each of whose p the run
estimated from 1,000,000 permutations. And fifteen that nobody registered: each of the two find-spot leave-outs
against three parts of the late stratum (Haghia Triada alone, the late stratum without Khania, Khania alone); the
leave-out without room III 8 with one more singleton left out (eight tests), and with the three singletons of the
sign left out. The fifteen were first counted by the reviewer of this script's first form, who made the split by
Khania after the late singletons had been listed by site; they were chosen after the result was seen and have no
weight.

Inputs. The layer and the dating table through the registered script's load_inputs(registered=True), which stops
unless the layer, the dating table, its script, R458's script and the registration are the pinned texts (an adoption
round that classifies the registered script covers this one: it opens no file of the layer itself); the registered
report, reports/r744/commodity_mix_by_date.json; and the site's list of signs, data/lineara.xyz/ideograms.js, for the
names of the five glyphs.
Outputs: reports/r744/after_the_run.json, analysis/r744_after_the_run_results.txt.
Claim ceiling. Counts of spellings in one layer and recounts of the registered statistic. That a sign is not written
in a group of documents of this layer says nothing of documents that are lost, and nothing here separates date from
place: no site holds commodity tokens in both strata (the registration).
Standard library only; no random draw.
"""
from __future__ import annotations

import collections
import importlib.util
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "r744" / "commodity_mix_by_date.json"
SIGN_LIST = ROOT / "data" / "lineara.xyz" / "ideograms.js"
OUT_JSON = ROOT / "reports" / "r744" / "after_the_run.json"
OUT_RESULTS = ROOT / "analysis" / "r744_after_the_run_results.txt"
SIGN = "HIDE"                       # the site's name for the numbered sign *180
NUMBER = "180"
# the five code points that the site's list names with HIDE or *180: the plain sign and four complex signs
GLYPHS = {"\U00010652": ("*180", "HIDE+[?]"), "\U00010703": ("HIDE+SA+B",), "\U00010704": ("HIDE+SA+L",),
          "\U00010705": ("HIDE+B",), "\U00010706": ("HIDE+L",)}
GLYPH_FIELDS = ("words", "parsedInscription", "transcription")
ROOM, VANO = "Malia, Palace room III 8", "Phaistos, Vano 25"
KHANIA = "Khania"

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)


def _load(name: str):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "analysis" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def classes(tokens: list) -> dict:
    c = collections.Counter(tokens)
    return dict(sorted(c.items(), key=lambda x: (-x[1], x[0])))


def names_in_the_sign_list() -> dict:
    """glyph -> the names that the site's list gives it, for the glyphs whose name holds HIDE or is *180."""
    out = collections.OrderedDict()
    for g, name in re.findall(r'\["([^"]+)","([^"]+)"\]', SIGN_LIST.read_text(encoding="utf-8")):
        if SIGN in name or name == "*" + NUMBER:
            out.setdefault(g, []).append(name)
    return {g: tuple(v) for g, v in out.items()}


def place_by_place(words: list, tokens: list) -> dict:
    """The i-th word of a record against the i-th token of its transliteration: how many words hold one of the five
    glyphs, how many tokens hold the sign's name, and at how many places both stand, a glyph stands without the
    name, or the name without a glyph. The two lists must align (ValueError)."""
    if len(words) != len(tokens):
        raise ValueError("the words and their transliteration do not align")
    has_glyph = [any(g in str(x) for g in GLYPHS) for x in words]
    has_name = [SIGN in str(x).upper() for x in tokens]
    pairs = list(zip(has_glyph, has_name))
    return {"words_with_a_glyph": sum(has_glyph), "tokens_with_the_name": sum(has_name),
            "glyph_and_name_at_one_place": sum(1 for g, n in pairs if g and n),
            "glyph_without_the_name": sum(1 for g, n in pairs if g and not n),
            "name_without_a_glyph": sum(1 for g, n in pairs if n and not g)}


def cells(mix, early: list, late: list) -> dict:
    """The cells of the registered statistic for two lists of documents: a class stands by itself where its expected
    count is at least 1 in both rows; all the others make one cell."""
    e = collections.Counter(t for d in early for t in d["tokens"])
    la = collections.Counter(t for d in late for t in d["tokens"])
    n1, n2 = sum(e.values()), sum(la.values())
    n = n1 + n2
    alone, pooled = [], []
    for c in sorted(set(e) | set(la)):
        col = e[c] + la[c]
        row = {"class": c, "early": e[c], "late": la[c]}
        (alone if (n1 * col / n >= 1.0 and n2 * col / n >= 1.0) else pooled).append(row)
    po1, po2 = sum(x["early"] for x in pooled), sum(x["late"] for x in pooled)
    return {"early_tokens": n1, "late_tokens": n2, "a_class_stands_alone_from": n / n1, "alone": alone,
            "pooled": pooled, "pooled_early": po1, "pooled_late": po2,
            "pooled_expected_early": n1 * (po1 + po2) / n,
            "chi2": mix.chi2_tokens([d["tokens"] for d in early], [d["tokens"] for d in late])}


def exact_test(mix, early: list, late: list) -> dict:
    """The registered test counted exactly: every arrangement of the early label within the registered bins of
    document size (each bin keeps its number of early documents), the statistic by the registered function.
    p = the arrangements whose statistic is the observed one or more / all arrangements (the observed one among
    them)."""
    cls = sorted({t for d in early + late for t in d["tokens"]})
    idx = {c: i for i, c in enumerate(cls)}
    k = len(cls)

    def vec(d):
        v = [0] * k
        for t in d["tokens"]:
            v[idx[t]] += 1
        return tuple(v)

    tot, obs_e = [0] * k, [0] * k
    by_bin = collections.defaultdict(lambda: [collections.Counter(), 0])
    for is_early, ds in ((True, early), (False, late)):
        for d in ds:
            v = vec(d)
            for i, x in enumerate(v):
                tot[i] += x
                obs_e[i] += x if is_early else 0
            cell = by_bin[mix.size_bin(len(d["tokens"]))]
            cell[0][v] += 1
            cell[1] += 1 if is_early else 0
    n_all = sum(tot)
    obs = mix.chi2_fast(obs_e, tot, n_all)
    total = collections.Counter({tuple([0] * k): 1})          # the early stratum's count vector -> arrangements
    for b in sorted(by_bin):
        kinds, ne = by_bin[b]
        if ne == 0:
            continue
        items = sorted(kinds.items())
        dist = collections.Counter()

        def choose(i, left, acc, ways):
            if left == 0:
                dist[acc] += ways
                return
            if i == len(items):
                return
            v, c = items[i]
            for take in range(0, min(c, left) + 1):
                choose(i + 1, left - take, tuple(a + take * x for a, x in zip(acc, v)), ways * math.comb(c, take))

        choose(0, ne, tuple([0] * k), 1)
        nxt = collections.Counter()
        for a, wa in total.items():
            for v, wb in dist.items():
                nxt[tuple(x + y for x, y in zip(a, v))] += wa * wb
        total = nxt
    ways = sum(total.values())
    ge = sum(n for e, n in total.items() if mix.chi2_fast(list(e), tot, n_all) >= obs - mix.EPS)
    return {"chi2": obs, "p": ge / ways, "at_or_above": ge, "arrangements": ways, "early_documents": len(early),
            "late_documents": len(late)}


def build() -> dict:
    mix = _load("r744_commodity_mix_by_date")
    r458 = _load("r458_diachronic_axis")
    layer, rows = mix.load_inputs(registered=True)
    docs = mix.documents(layer, rows)
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    by_id = {d["id"]: d for d in docs}
    doc_of = {r["record"]: r["document"] for r in rows}
    if names_in_the_sign_list() != GLYPHS:
        raise SystemExit("the site's list of signs does not name the five glyphs as this script has them")

    # ---------------------------------------------------------------- PART A (a): the sign, by name and by glyph
    sign_tokens, number_tokens, by_glyph = [], [], []
    for name in sorted(layer):
        rec = layer[name]
        d = by_id.get(doc_of.get(name, ""))
        where = {"record": name, "support": rec.get("support") or "", "site": rec.get("site") or "",
                 "document": d["id"] if d else "", "stratum": d["stratum"] if d else "not on a support of account",
                 "layer_findspot": rec.get("findspot") or "", "layer_context": rec.get("context") or ""}
        for cls, v in r458.tokens_classified(rec.get("transliteratedWords") or []):
            if SIGN in v.upper() or NUMBER in v:
                (sign_tokens if SIGN in v.upper() else number_tokens).append({**where, "token": v, "reader_class": cls})
        counts = {}
        for field in GLYPH_FIELDS:
            v = rec.get(field)
            text = " ".join(map(str, v)) if isinstance(v, list) else str(v or "")
            counts[field] = sum(text.count(g) for g in GLYPHS)
        # place by place: the i-th word against the i-th token of the transliteration
        try:
            places = place_by_place(rec.get("words") or [], rec.get("transliteratedWords") or [])
        except ValueError as exc:
            raise SystemExit(f"{name}: {exc}") from None
        if any(counts.values()) or places["tokens_with_the_name"]:
            by_glyph.append({**where, **counts, **places})
    sign_documents = collections.OrderedDict()
    for t in sign_tokens:
        cell = sign_documents.setdefault(t["document"] or t["record"], {
            "stratum": t["stratum"], "support": t["support"], "site": t["site"], "tokens": 0,
            "layer_findspot": t["layer_findspot"], "layer_context": t["layer_context"]})
        cell["tokens"] += 1
    by_stratum = collections.Counter(c["stratum"] for c in sign_documents.values())

    # ---------------------------------------------------------------- PART A (b): the early tokens as written
    early = [d for d in docs if d["stratum"] == mix.EARLY and d["tokens"]]
    late = [d for d in docs if d["stratum"] == mix.LATE and d["tokens"]]

    def named_tokens(d: dict) -> list:
        toks = []
        for name in d["records"]:
            for cls, v in r458.tokens_classified(layer[name].get("transliteratedWords") or []):
                base = r458.commodity_base(v) if cls == "LOGO" else (mix.QI_IS if v == "QI" else None)
                if base:
                    toks.append({"record": name, "as_written": v, "counts_for": base, "holds_a_bracket": "[" in v,
                                 "lost_element": "+[ ]" in v, "group_of_signs": "-" in v,
                                 "holds_the_sign": SIGN in v.upper(),
                                 "complex_sign_with_a_glyph": v in {n for names in GLYPHS.values() for n in names
                                                                    if n not in ("*180", "HIDE+[?]")}})
        if [t["counts_for"] for t in toks] != d["tokens"]:
            raise SystemExit(f"{d['id']}: the tokens are not the registered reader's")
        return toks

    written = [{"id": d["id"], "spot": d["spot"], "period": d["period"], "doubted": d["doubted"],
                "tokens": named_tokens(d)} for d in early]
    all_written = [t for d in written for t in d["tokens"]]
    late_written = [t for d in late for t in named_tokens(d)]
    with_sign = [t for t in all_written if t["holds_the_sign"]]
    early_tokens = {
        "named": len(all_written),
        "holding_a_bracket": sum(1 for t in all_written if t["holds_a_bracket"]),
        "with_a_lost_element": sum(1 for t in all_written if t["lost_element"]),
        "holding_the_sign": len(with_sign),
        "of_them_holding_a_bracket": sum(1 for t in with_sign if t["holds_a_bracket"]),
        "of_them_with_a_lost_element": sum(1 for t in with_sign if t["lost_element"]),
        "of_them_complex_signs_with_a_glyph": sum(1 for t in with_sign if t["complex_sign_with_a_glyph"]),
        "of_them_in_a_group_of_signs": sum(1 for t in with_sign if t["group_of_signs"]),
        "of_them_the_plain_sign": sum(1 for t in with_sign if t["as_written"] == "HIDE+[?]"),
        "late_named": len(late_written),
        "late_holding_a_bracket": sum(1 for t in late_written if t["holds_a_bracket"]),
        "late_with_a_lost_element": sum(1 for t in late_written if t["lost_element"]),
        "registered_margin": {s: report["margins"]["reach"][s]["named_with_a_lost_element"]
                              for s in (mix.EARLY, mix.LATE)}}
    if (early_tokens["holding_a_bracket"], early_tokens["late_holding_a_bracket"]) != (
            early_tokens["registered_margin"][mix.EARLY], early_tokens["registered_margin"][mix.LATE]):
        raise SystemExit("the tokens that hold a '[' are not the registered margin's")

    # ---------------------------------------------------------------- PART A (c): the cells of the two leave-outs
    without_room = [d for d in early if d["spot"] != ROOM]
    without_vano = [d for d in early if d["spot"] != VANO]

    def by_spot(ds: list) -> dict:
        out = collections.OrderedDict()
        for d in ds:
            out.setdefault(d["spot"], []).extend(d["tokens"])
        return {k: classes(v) for k, v in out.items()}

    room_cells = cells(mix, without_room, late)
    pooled_of_room = {x["class"] for x in room_cells["pooled"]}
    singletons = collections.OrderedDict()
    for site in sorted({d["site"] for d in late}):
        ones = [d["tokens"][0] for d in late if d["site"] == site and len(d["tokens"]) == 1]
        if ones:
            singletons[site] = {"singletons": len(ones), "classes": classes(ones),
                                "in_the_pooled_cell": sum(1 for t in ones if t in pooled_of_room)}
    leave_outs = {
        "without_room_iii_8": {"documents": len(without_room), "by_find_spot": by_spot(without_room),
                               "cells": room_cells,
                               "early_singletons_in_the_pooled_cell": sum(
                                   1 for d in without_room if d["tokens"][0] in pooled_of_room),
                               "late_singletons_by_site": singletons},
        "without_vano_25": {"documents": len(without_vano), "by_find_spot": by_spot(without_vano),
                            "cells": cells(mix, without_vano, late)},
        "early_without_the_sign": classes([t for d in early for t in d["tokens"] if t != SIGN])}

    # ---------------------------------------------------------------- PART A (d): documents; the other cut
    mm2 = ("MMII", "MMIIA", "MMIIB")
    documents = {"early_with_a_token": len(early),
                 "early_counting_the_sign": [d["id"] for d in early if SIGN in d["tokens"]],
                 "early_holding_the_sign_in_a_token_counted_otherwise": sorted(
                     {d["id"] for d in written for t in d["tokens"]
                      if t["holds_the_sign"] and t["counts_for"] != SIGN}),
                 "late_with_a_token": len(late),
                 "late_counting_the_sign": [d["id"] for d in late if SIGN in d["tokens"]],
                 "by_the_other_cut": {
                     "early_documents": [d["id"] for d in early if d["period"] in mm2],
                     "early_tokens_counted_for_the_sign": sum(d["tokens"].count(SIGN) for d in early
                                                              if d["period"] in mm2),
                     "late_tokens_counted_for_the_sign": sum(d["tokens"].count(SIGN) for d in early
                                                             if d["period"] not in mm2),
                     "early_tokens_left_without_vano_25": sum(len(d["tokens"]) for d in early
                                                              if d["period"] in mm2 and d["spot"] != VANO)}}
    # the early stratum of each registered arm, and what is left of it when a find spot of more than one of its
    # documents is left out (an arm is one test; the registered rule's leave-outs were not made for it)
    arms = collections.OrderedDict()
    for arm in mix.ARMS:
        e_docs = mix.arm_docs(docs, arm)[0]
        spots = collections.OrderedDict()
        for d in e_docs:
            spots.setdefault(d["spot"], []).append(d)
        arms[arm] = {"early_documents": len(e_docs), "early_tokens": sum(len(d["tokens"]) for d in e_docs),
                     "tokens_left_without": {spot: sum(len(d["tokens"]) for d in e_docs if d["spot"] != spot)
                                             for spot, ds in spots.items() if len(ds) > 1}}
    documents["the_arms_early_strata"] = arms

    # ---------------------------------------------------------------- PART A (e): the planted nulls, by donor
    ex = report["positive_control"]["nulls_at_the_real_sizes"]
    donors = [{"donor": x["donor"], "sets": x["sets"], "rejected": x["rejected"],
               "tokens": by_id[x["donor"]]["tokens"], "site": by_id[x["donor"]]["site"]}
              for x in ex["by_donor_of_the_largest"]]
    worst = max(donors, key=lambda x: x["rejected"])
    reference = classes([t for d in late if d["site"] == mix.REFERENCE_SITE for t in d["tokens"]])
    if reference != report["late"]["mix_by_site"][mix.REFERENCE_SITE]:
        raise SystemExit("the reference's mix is not the registered report's")
    if classes([t for d in early for t in d["tokens"]]) != report["early"]["mix"]:
        raise SystemExit("the early mix is not the registered report's")

    # ---------------------------------------------------------------- PART A (f): the dating table
    src = {r["document"]: r["source"] for r in rows}
    table = {"records": len(rows), "with_a_period": sum(1 for r in rows if r["period"]),
             "with_a_find_spot": sum(1 for r in rows if r["find_spot"]),
             "records_by_source": dict(collections.Counter(r["source"] for r in rows)),
             "late_documents_with_a_token_by_source": dict(collections.Counter(src[d["id"]] for d in late)),
             "early_documents_with_a_find_spot": [sum(1 for d in docs if d["stratum"] == mix.EARLY and d["find_spot"]),
                                                  sum(1 for d in docs if d["stratum"] == mix.EARLY)],
             "late_documents_with_a_token_and_a_find_spot": [sum(1 for d in late if d["find_spot"]), len(late)]}

    # ---------------------------------------------------------------- PART B: post hoc tests, exact
    parts = collections.OrderedDict([
        ("the whole late stratum", late),
        ("Haghia Triada alone", [d for d in late if d["site"] == mix.REFERENCE_SITE]),
        ("the late stratum without Khania", [d for d in late if d["site"] != KHANIA]),
        ("Khania alone", [d for d in late if d["site"] == KHANIA])])
    registered = {r["left_out"]: r for r in report["leave_one_out"]["rows"]}
    tests = collections.OrderedDict()
    for key, e_docs, spot in (("without_room_iii_8", without_room, ROOM), ("without_vano_25", without_vano, VANO)):
        tests[key] = {"registered_p": registered[spot]["p"], "registered_n_perm": registered[spot]["n_perm"],
                      "against": {name: exact_test(mix, e_docs, l_docs) for name, l_docs in parts.items()}}
    one_more = [{"also_left_out": d["id"], "its_token": d["tokens"][0], "spot": d["spot"],
                 **exact_test(mix, [x for x in without_room if x is not d], late)} for d in without_room]
    no_sign = exact_test(mix, [d for d in without_room if d["tokens"] != [SIGN]], late)
    # the thirteen registered tests, counted: the test on the whole stratum and the twelve leave-outs of the report
    thirteen = [{"test": "the whole stratum", "registered_p": report["test"]["p"],
                 "registered_exceed": report["test"]["exceed"], "registered_n_perm": report["test"]["n_perm"],
                 **exact_test(mix, early, late)}]
    for row in report["leave_one_out"]["rows"]:
        key = "id" if row["kind"] == "document" else "spot"
        thirteen.append({"test": f"without {row['kind']} {row['left_out']}", "registered_p": row["p"],
                         "registered_exceed": row["exceed"], "registered_n_perm": row["n_perm"],
                         **exact_test(mix, [d for d in early if d[key] != row["left_out"]], late)})

    return {
        "round": "R744",
        "status": ("post hoc: written after the registered verdict was read; part A lists and counts, part B "
                   "counts tests exactly, the thirteen registered ones again and fifteen that were chosen after the "
                   "result was seen; nothing here has a weight"),
        "registered": {"verdict": report["verdict"], "report": REPORT.relative_to(ROOT).as_posix(),
                       "registration_text_sha256": report["registration"]["text_sha256"]},
        "part_a": {
            "the_sign": {"name": SIGN, "tokens_in_the_layer": len(sign_tokens), "tokens": sign_tokens,
                         "documents": sign_documents, "documents_by_stratum": dict(by_stratum),
                         "tokens_counted_for_it_by_the_reader": sum(1 for t in all_written
                                                                    if t["counts_for"] == SIGN),
                         "tokens_180": number_tokens,
                         "glyphs": {f"U+{ord(g):05X}": list(names) for g, names in GLYPHS.items()},
                         "records_with_a_glyph": by_glyph,
                         "words_with_a_glyph": sum(x["words_with_a_glyph"] for x in by_glyph),
                         "glyph_and_name_at_one_place": sum(x["glyph_and_name_at_one_place"] for x in by_glyph),
                         "glyph_without_the_name": sum(x["glyph_without_the_name"] for x in by_glyph),
                         "name_without_a_glyph": sum(x["name_without_a_glyph"] for x in by_glyph),
                         "records_with_a_glyph_in_the_transcription_alone": [
                             x["record"] for x in by_glyph if x["transcription"] and not x["words"]]},
            "early_tokens_as_written": written, "early_tokens": early_tokens, "leave_outs": leave_outs,
            "documents": documents,
            "planted_nulls_at_the_real_sizes": {
                "rejected": ex["rejected"], "planted_sets": ex["planted_sets"], "rate": ex["rate"],
                "by_donor_of_the_largest": donors, "reference_mix": reference,
                "without_the_donor_with_the_most": {"donor": worst["donor"],
                                                    "rejected": ex["rejected"] - worst["rejected"],
                                                    "planted_sets": ex["planted_sets"] - worst["sets"]}},
            "dating_table": table},
        "part_b_post_hoc_tests": {
            "what": ("exact: every arrangement of the early label within the registered bins, the registered "
                     "statistic. The thirteen registered tests again, and fifteen that nobody registered: they were "
                     "chosen after the result was seen and have no weight"),
            "the_registered_tests_counted_exactly": thirteen,
            "the_find_spot_leave_outs": tests,
            "without_room_iii_8_and_one_more_singleton": one_more,
            "without_room_iii_8_and_the_three_singletons_of_the_sign": no_sign},
    }


def write_results(r: dict) -> None:
    a, b = r["part_a"], r["part_b_post_hoc_tests"]
    s = a["the_sign"]
    w("R744 -- AFTER THE REGISTERED RUN (post hoc: nothing here was registered; no weight)")
    w("=" * 100)
    w(f"registered verdict: {r['registered']['verdict']} ({r['registered']['report']})")
    w()
    w("PART A -- LISTS AND COUNTS (no test)")
    w()
    w(f"(a) THE SIGN {s['name']} (the site's name for *180) IN THE WHOLE LAYER, BY NAME: {s['tokens_in_the_layer']} "
      "tokens")
    for name, c in s["documents"].items():
        tail = (f"; the layer's own fields: findspot '{c['layer_findspot']}', context '{c['layer_context']}'"
                if c["stratum"] == "not on a support of account" else "")
        w(f"  {name:<8} {c['tokens']} token(s); {c['site']}; support {c['support']}; {c['stratum']}{tail}")
    w("  the documents that hold it, by stratum: "
      + ", ".join(f"{k} {v}" for k, v in sorted(s["documents_by_stratum"].items())))
    w(f"  tokens that the registered reader counts for it: {s['tokens_counted_for_it_by_the_reader']}")
    w(f"  tokens '{NUMBER}' in the layer: " + ("; ".join(
        f"{t['record']} (class {t['reader_class']}"
        + (": a numeral, not the sign" if t["reader_class"] == "NUM" else "") + f"; {t['stratum']})"
        for t in s["tokens_180"]) or "none"))
    w("    BY GLYPH (" + ", ".join(f"{k} {' = '.join(v)}" for k, v in s["glyphs"].items()) + "):")
    for x in s["records_with_a_glyph"]:
        w(f"  {x['record']:<7} words {x['words']}, parsedInscription {x['parsedInscription']}, transcription "
          f"{x['transcription']}; tokens with the name {x['tokens_with_the_name']}; {x['stratum']}")
    w(f"  place by place (the i-th word against the i-th token): {s['words_with_a_glyph']} words hold one of the "
      f"glyphs; glyph and name at one place {s['glyph_and_name_at_one_place']}; a glyph without the name "
      f"{s['glyph_without_the_name']}; the name without a glyph {s['name_without_a_glyph']}; a glyph in the "
      "transcription alone: " + (", ".join(s["records_with_a_glyph_in_the_transcription_alone"]) or "none"))
    w()
    w("(b) THE EARLY DOCUMENTS WITH A COMMODITY TOKEN: the named tokens as the layer writes them")
    for d in a["early_tokens_as_written"]:
        w(f"  {d['id']:<6} {d['spot']:<34} " + "; ".join(
            f"{t['as_written']} -> {t['counts_for']}" for t in d["tokens"]))
    e = a["early_tokens"]
    w(f"  {e['named']} named tokens; {e['holding_a_bracket']} hold a '[' (the registered margin's "
      f"{e['registered_margin']['EARLY']}, which it calls 'written with a lost element'); {e['with_a_lost_element']} "
      "are written with a lost element ('+[ ]')")
    w(f"  {e['holding_the_sign']} hold the sign: {e['of_them_complex_signs_with_a_glyph']} complex signs with a glyph "
      f"of their own, {e['of_them_with_a_lost_element']} the sign with a lost element, "
      f"{e['of_them_the_plain_sign']} the plain sign, {e['of_them_in_a_group_of_signs']} in a group of signs joined "
      f"by hyphens; {e['of_them_holding_a_bracket']} of the {e['holding_the_sign']} hold a '['")
    w(f"  late: {e['late_named']} named tokens; {e['late_holding_a_bracket']} hold a '[' (the registered margin's "
      f"{e['registered_margin']['LATE']}); {e['late_with_a_lost_element']} written with a lost element")
    w()
    w("(c) THE CELLS OF THE REGISTERED STATISTIC IN THE TWO FIND-SPOT LEAVE-OUTS")
    for key, label in (("without_room_iii_8", "without room III 8 of Malia"),
                       ("without_vano_25", "without Vano 25 of Phaistos")):
        x = a["leave_outs"][key]
        c = x["cells"]
        w(f"  {label}: {x['documents']} documents, {c['early_tokens']} tokens against {c['late_tokens']}; chi2 "
          f"{c['chi2']:.2f}; a class stands by itself from {c['a_class_stands_alone_from']:.1f} tokens")
        for spot, cl in x["by_find_spot"].items():
            w(f"    {spot}: " + ", ".join(f"{k} {n}" for k, n in cl.items()))
        w("    classes by themselves (early|late): "
          + ", ".join(f"{y['class']} {y['early']}|{y['late']}" for y in c["alone"]))
        w("    the one pooled cell (early|late): "
          + ", ".join(f"{y['class']} {y['early']}|{y['late']}" for y in c["pooled"])
          + f" -> early {c['pooled_early']} (expected {c['pooled_expected_early']:.2f}), late {c['pooled_late']}")
    x = a["leave_outs"]["without_room_iii_8"]
    w(f"  without room III 8: {x['early_singletons_in_the_pooled_cell']} of the {x['documents']} early singletons are "
      "in the pooled cell; the late singletons by site:")
    for site, c in x["late_singletons_by_site"].items():
        w(f"    {site}: {c['singletons']} ({', '.join(f'{k} {n}' for k, n in c['classes'].items())}); in the pooled "
          f"cell {c['in_the_pooled_cell']}")
    w("  the early tokens with the sign set aside: "
      + ", ".join(f"{k} {n}" for k, n in a["leave_outs"]["early_without_the_sign"].items()))
    w()
    d = a["documents"]
    oc = d["by_the_other_cut"]
    more = d["early_holding_the_sign_in_a_token_counted_otherwise"]
    w("(d) DOCUMENTS THAT COUNT A TOKEN FOR THE SIGN")
    w(f"  early: {len(d['early_counting_the_sign'])} of {d['early_with_a_token']} "
      f"({', '.join(d['early_counting_the_sign'])}); holding it in a token counted otherwise: "
      f"{', '.join(more) or 'none'}")
    w(f"  late: {len(d['late_counting_the_sign'])} of {d['late_with_a_token']}")
    w(f"  by the other cut (MM II early; MM III and LM I late): the early stratum is {len(oc['early_documents'])} "
      f"documents with {oc['early_tokens_counted_for_the_sign']} tokens counted for the sign, the late stratum holds "
      f"{oc['late_tokens_counted_for_the_sign']}; with Vano 25 left out {oc['early_tokens_left_without_vano_25']} "
      "early token is left")
    w("  the early stratum of each registered arm, and the tokens left when a find spot of more than one of its "
      "documents is left out:")
    for arm, x in d["the_arms_early_strata"].items():
        w(f"    {arm}: {x['early_documents']} documents, {x['early_tokens']} tokens; left without "
          + "; ".join(f"{spot}: {n}" for spot, n in x["tokens_left_without"].items()))
    w()
    p = a["planted_nulls_at_the_real_sizes"]
    wo = p["without_the_donor_with_the_most"]
    w(f"(e) THE PLANTED NULLS AT THE REAL SIZES (the registered report: {p['rejected']} of {p['planted_sets']} "
      f"rejected = {p['rate']:.4f}), by the donor of the document of seven tokens")
    for x in p["by_donor_of_the_largest"]:
        w(f"  {x['donor']:<10} {x['rejected']:>3} of {x['sets']}: {' '.join(x['tokens'])}")
    w(f"  without {wo['donor']}: {wo['rejected']} of {wo['planted_sets']} = "
      f"{wo['rejected'] / wo['planted_sets']:.4f}")
    w("  the reference's mix: " + ", ".join(f"{k} {n}" for k, n in p["reference_mix"].items()))
    w()
    t = a["dating_table"]
    w(f"(f) THE DATING TABLE: {t['records']} records; {t['with_a_period']} with a period, {t['with_a_find_spot']} with "
      "a find spot; by source: " + ", ".join(f"{k} {n}" for k, n in sorted(t["records_by_source"].items())))
    w("  late documents with a token, by the source of their period: "
      + ", ".join(f"{k} {n}" for k, n in sorted(t["late_documents_with_a_token_by_source"].items()))
      + f"; with a find spot {t['late_documents_with_a_token_and_a_find_spot'][0]} of "
      f"{t['late_documents_with_a_token_and_a_find_spot'][1]}; early documents with a find spot "
      f"{t['early_documents_with_a_find_spot'][0]} of {t['early_documents_with_a_find_spot'][1]}")
    w()
    w("PART B -- TESTS COUNTED EXACTLY (post hoc: the thirteen registered tests again, and fifteen that nobody "
      "registered, chosen after the result was seen; no weight)")
    w()
    w("THE THIRTEEN REGISTERED TESTS, every arrangement counted (the run's estimate from its permutations beside)")
    for y in b["the_registered_tests_counted_exactly"]:
        w(f"  {y['test']:<46} chi2 {y['chi2']:7.2f}  p = {y['p']:.3e}  ({y['at_or_above']} of {y['arrangements']}); "
          f"the run: {y['registered_p']:.6f} ({y['registered_exceed']} of {y['registered_n_perm']})")
    w("THE FIFTEEN THAT NOBODY REGISTERED: each find-spot leave-out against three parts of the late stratum (six; its "
      "registered test, against the whole of it, stands first); the leave-out without room III 8 with one more "
      "singleton left out (eight), and with the three singletons of the sign left out (one)")
    for key, label in (("without_room_iii_8", "WITHOUT ROOM III 8 OF MALIA"),
                       ("without_vano_25", "WITHOUT VANO 25 OF PHAISTOS")):
        x = b["the_find_spot_leave_outs"][key]
        w(f"{label} (the registered run: p = {x['registered_p']:.6f} from {x['registered_n_perm']} permutations)")
        for name, y in x["against"].items():
            w(f"  against {name:<32} chi2 {y['chi2']:7.2f}  p = {y['p']:.6f}  ({y['at_or_above']} of "
              f"{y['arrangements']} arrangements; late documents {y['late_documents']})")
    w("WITHOUT ROOM III 8 AND ONE MORE SINGLETON, against the whole late stratum")
    for y in b["without_room_iii_8_and_one_more_singleton"]:
        w(f"  also without {y['also_left_out']:<6} ({y['its_token']}; {y['spot']}): chi2 {y['chi2']:6.2f}  "
          f"p = {y['p']:.6f}")
    y = b["without_room_iii_8_and_the_three_singletons_of_the_sign"]
    w(f"  also without the three singletons of the sign: chi2 {y['chi2']:6.2f}  p = {y['p']:.6f}")


def main() -> dict:
    r = build()
    OUT_JSON.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    write_results(r)
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(_out))
    return r


if __name__ == "__main__":
    main()
