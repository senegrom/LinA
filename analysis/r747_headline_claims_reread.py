"""
R747 -- THE HEADLINE CLAIMS READ AGAIN: WHAT EACH NUMBER RESTS ON (post hoc)
============================================================================

Why. R712 and R745 asked whether the synopsis's numbers come out again on the current corpus. They do. This round asks
the question before that one: does the number carry the sentence it is quoted for? It reads the code behind the claims
that head README, ABSTRACT, STATE, FINDINGS and the paper, and counts what the sentence leaves out.

What is counted (each part a function; the corpus is the current layer).
1. function_tier(): what R490's tier FUNCTION rests on. Two of its rules look at nothing but the spelling of a word in
   plain signs (two or more standard syllabograms): is_pn_shaped() calls it a personal-name slot; and before that
   has_commodity_unit() takes the syllable NI inside it for the sign of figs. The words that either rule puts into the
   tier are its PLAIN WORDS: unread, names or not. They are split by where they stand: in a counted entry (directly
   before a numeral, or before a logogram or numbered sign that a numeral follows, in the same row of the text), or
   elsewhere. An entry shows a word's place, not what the word names: a person, a place, a thing. The rest of the tier
   is told apart by what puts it there (a '+', '-VS', a commodity sign, a hand-made list, a later round's test).
   shares() divides everything written and not damaged (R559's sum of the lexical tokens and the numerals).
2. name_rule_on_linear_b(): the function is_pn_shaped() on a script whose words are known, from the two committed tables
   of the Zolden layer: how many of Linear B's words it calls names, how many of these stand in a name slot at least
   once, and how many of their tokens are the common words typed below (VOCABULARY, a lower bound of what the rule gets
   wrong; some of them stand in a name slot too, so that the slot table is no list of names either).
3. read_tier(): what R490 counts as READ, by its own reasons, with the names of the words that are no commodity sign.
4. template(): R478's pairs of slots. How many say only that the number comes last; what a rule that knows nothing else
   ('the number last, the rest at random') scores in the exact order of an entry, beside the template and pure chance;
   and the pairs without a number.
5. without_the_rows(): the rows of the digital text are the editors' entries, not lines of the tablet. The same tokens
   in one stream, cut at the numerals alone: how often a word stands before a logogram, and a numbered sign before one.
6. order_on_the_drawings(): whether the text's order is the tablet's, by the sign boxes of lineara.xyz's maps of the
   drawings (local input; the part is kept from the report on disk where the maps are not at hand).
7. typology(): R411's own main(), which types Linear A as 'isolating-leaning', on Linear A as R411 takes it, on Linear A
   without the single signs, and on Linear B (Mycenaean Greek, an inflecting language) at Linear A's size, twice five
   draws. What it computes is a tally of heuristics, whose leader is taken here with its ties (max() gives a tie to the
   type that it lists first, 'agglutinative'); its 'PRIMARY VERDICT' is a fixed string, read here from every run. Beside
   it the within-word mutual information less its shuffle mean, the number that the claim quotes (local input:
   linearb.xyz; kept from the report on disk where it is not at hand).
8. fraction_relations(): R507 'pins' the sign read 1/8 by relations whose right-hand side is the site's label of two
   signs written together. Here each such label is set beside the sum of the site's labels of its two signs.
9. fraction_order(): the order in which fraction signs stand in one number, which no round had used, against the site's
   values and against those that Corazza and others published in 2020 (as an encyclopaedia's table of them gives them;
   the paper itself was not read).
10. written_sums(): the 'ladder' of the commodities is the order of the numbers written with them (R475: a row's number
   goes to the first sign of the row or, if it has none, to the sign of the heading over it; total rows aside). Here
   R475's own functions on the current corpus, in the documents that it takes, for Haghia Triada and elsewhere; and the
   same with three gaps of that harvest closed: a row whose quantity is a fraction alone is an entry (R475 reads it as
   a heading and hands its sign down), a commodity's sign counts inside a '+' compound, and the animals count by their
   numbered signs too (R475, R529 and R552 know them by name only; R479 had counted the signs). R529 and R552 had
   printed figs above oil at Haghia Triada before.
11. ceiling(): R572's 'reachable ceiling' leaves out the opaque types of one or two occurrences. How many plain words
   occur once or twice as well, and what is left if they stand in that wall too.
12. hands(): R464's 'hand-purity' of the nodules of Haghia Triada. How many of the hands (Godart's, in GORILA V) write
   one text, with the nine entries of the digital text (from Younger's commentary) that GORILA V has not (p. 87-103;
   p. 93, with HT Wa 1296-1347, is blank in the copy at hand) and without them. The digital text cuts GORILA V's hands
   100 to 106 to '10'.
13. ht_8(): the two lists of HT 8, whose headings write 10 and 5, summed with the site's values of the fractions.

What is not done. No claim's status in R712 or R745 is re-issued: a status says that a number comes out again. No tier
is reassigned and no edition is regenerated by this script. No reading, value, name or affiliation follows.
Claim ceiling. A statement about the project's own sentences. Post hoc; no registration; seeds fixed.
Usage: r747_headline_claims_reread.py    (LINA_LINEARB_JS and LINA_SIGNREADER_DEFAULT for parts 7 and 6)
"""
from __future__ import annotations

import collections
import csv
import hashlib
import importlib.util
import io
import itertools
import json
import math
import os
import random
import re
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
ZOLDEN = ROOT / "data" / "external" / "zolden"
BASELINE = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
R712_REPORT = ROOT / "reports" / "r712" / "synopsis_recheck.json"
R745_REPORT = ROOT / "reports" / "r745" / "synopsis_on_computed_quantities.json"
OUT_JSON = ROOT / "reports" / "r747" / "headline_claims_reread.json"
OUT_RESULTS = ROOT / "analysis" / "r747_headline_claims_reread_results.txt"
LB_JS = os.environ.get("LINA_LINEARB_JS")
READER = os.environ.get("LINA_SIGNREADER_DEFAULT")
LACUNA = "\U0001076b"
NAME_RULE = "personal-name SLOT (name-shaped, owner/contributor)"
DRAWS, SHUFFLES, SEED = 5, 20, 747

# common words of Linear B that are no names: from the glosses of linearb.xyz and the handbooks, typed by the lead
VOCABULARY = """pa-ro ko-wo pe-mo o-na-to e-ke to-so-de ko-to-na ko-wa to-so te-o-jo ke-ke-me-na da-mo do-e-ro do-e-ra
do-so-mo ka-ke-we o-pe-ro o-da-a2 ko-re-te o-pi me-zo-e to-sa pa-we-a o-pa wo-wo me-no a-pu-do-si ki-ti-me-na
ta-ra-si-ja e-ko-te e-ko-si o-no to-sa-de a-ja-me-no i-qi-ja ka-ko ko-no wo-ka we-je-ke-e po-ro-ko-re-te e-qe-ta
i-je-re-ja ko-to-no-o-ko pa-ra-jo o-u-qe o-u-di-do-si me-wi-jo-e te-o o-ka ta-ra-nu to-jo te-re-ta ka-ma pa-si-te-o-i
o-po-qo me-zo e-ru-ta-ra pe-i o-pi-i-ja-pi a-ja-me-na ke-ke-me a-ra-ro-mo-te-me-na to-pe-za e-ke-qe ke-ro-si-ja
a-ta-ra-si-jo i-je-re-u wa-na-ka-te-ro qa-si-re-u ku-ru-so a-ke-ro to-ko-so-ta e-re-ta""".split()

# GORILA's names of the fraction signs by their place after U+10740, and the values that Corazza and others proposed in
# 2020, as an encyclopaedia's table gives them, with JE as the sum of J and E. DOUBTFUL adds the two signs of the
# corpus's pairs whose value the table marks with a question mark. (The site's own values are read from its labels.)
SIGN = dict(zip(range(16), "A B D E F H J K L L2 L3 L4 L6 W X Y".split())) | {0x13: "A717", 0x15: "JE"}
F = Fraction
PUBLISHED = {"J": F(1, 2), "JE": F(3, 4), "E": F(1, 4), "B": F(1, 5), "D": F(1, 6), "F": F(1, 8), "K": F(1, 10),
             "L2": F(1, 20), "L3": F(1, 30), "L4": F(1, 40), "L6": F(1, 60)}
DOUBTFUL = {**PUBLISHED, "A": F(1, 24), "H": F(1, 16)}
# the ladder's groups by R475's heads of the commodity signs; the signs that belong to them and are no heads of R475's;
# the numbered signs of the animals (sheep, goats, cattle with their sex), which are no word where they stand alone
HEADS = {"GRA": "grain", "FAR": "grain", "OLE": "oil", "VIN": "wine", "FIG": "figs", "FIC": "figs", "OLIV": "olives",
         "CYP": "aromatics", "AROM": "aromatics", "CROC": "aromatics",
         **dict.fromkeys(("BOS", "OVIS", "CAP", "CAPm", "SUS"), "animals")}
MORE_HEADS = {"*131B": "wine", "*131C": "wine", "*OLIV": "olives"}
ANIMAL = re.compile(r"\*2[1-3][FM]")
# nodules of Haghia Triada to which the digital text gives a hand and GORILA V (p. 87-90) gives none
NO_HAND_IN_PRINT = (1022, 1025, 1030, 1034, 1041, 1045, 1047, 1048, 1181)
ACCOUNTS = ("Tablet", "3-sided bar", "4-sided bar")                     # R572's TAB_SUPPORTS, without the one 'Lames'
LABEL = {"¹⁄₂": F(1, 2), "1/2": F(1, 2), "¹⁄₃": F(1, 3), "¹⁄₄": F(1, 4), "³⁄₄": F(3, 4), "¹⁄₅": F(1, 5), "¹⁄₈": F(1, 8),
         "³⁄₈": F(3, 8), "⅝": F(5, 8), "¹⁄₁₆": F(1, 16), "13/20": F(13, 20), "≈ ¹⁄₆": F(1, 6), "≈ ¹⁄₄": F(1, 4)}


OLD_HOME = re.compile(r"[A-Z]:/OneDrive/Coding/LinA/")               # where the scripts up to R573 look for the project


def _load(name: str, rel: str):
    """A round's module, with what it prints at import kept off the screen. An old one names its files, and the folder
    from which it imports, by a fixed path; its text is read with this checkout in the place of that folder (since R757;
    before, the paper's script ran on one computer only)."""
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    keep, sys.stdout = sys.stdout, io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
    try:
        sys.path.insert(0, str(ROOT / "analysis"))
        text = OLD_HOME.sub(lambda _: ROOT.as_posix() + "/", (ROOT / rel).read_text(encoding="utf-8"))
        exec(compile(text, str(ROOT / rel), "exec"), mod.__dict__)
    finally:
        sys.stdout = keep
    return mod


def damaged(token: str) -> bool:
    """R547's rule, as R572 has it: a lacuna glyph, a lost ligated element, or an edge bracket ('[?]' is none)."""
    bare = token.replace("+[?]", "").replace("[?]", "").replace("[ ]", "")
    return LACUNA in token or "[ ]" in token or "[" in bare or "]" in bare


# ------------------------------------------------------------------------------------------- 1, 3: the coverage's tiers
def lexical_slots(layer: dict, r490) -> list:
    """R572's lexical universe: (record, index, token) of every token that is no structure, numeral or damaged word."""
    return [(rid, i, t) for rid, rec in layer.items() for i, t in enumerate(rec.get("transliteratedWords") or [])
            if not r490.is_structural(t) and not r490.is_numeral(t) and not damaged(t)]


def in_an_entry(tokens: list, i: int, r490) -> bool:
    """Whether the token at `i` stands in a counted entry: on its row (to the next line break) a numeral follows it
    directly, or after logograms and numbered signs alone."""
    row = list(itertools.takewhile(lambda t: t != "\n", tokens[i + 1:]))
    row = [t for t in row if not r490.is_structural(t)]
    while row and not r490.is_numeral(row[0]) and (row[0].startswith("*") or r490.tok_class(row[0]) == "LOGOGRAM"):
        row = row[1:]
    return bool(row) and r490.is_numeral(row[0])


def tiers(layer: dict, r490) -> dict:
    """{word: (tier, reason)} by R490's type_tier() on the lexical universe, with the slots."""
    slots = lexical_slots(layer, r490)
    occ = collections.Counter(t for _, _, t in slots)
    docs = collections.defaultdict(set)
    for rid, _, t in slots:
        docs[t].add(rid)
    return {"slots": slots, "occ": occ, "tier": {t: r490.type_tier(t, occ[t], len(docs[t])) for t in occ}}


def plain_words(x: dict, r490) -> set:
    """The words of the tier FUNCTION that have the shape of is_pn_shaped(): two or more plain signs, on none of R490's
    lists. All of them are there for their spelling alone, by the name rule or for the syllable NI."""
    return {t for t, (tier, _) in x["tier"].items() if tier == "FUNCTION" and r490.is_pn_shaped(t)}


def function_tier(layer: dict, r490, final: dict, baseline: dict) -> dict:
    """Part 1. `final` holds R572's counts on this corpus (R712's D1), which add what later rounds moved into the
    tier."""
    x = tiers(layer, r490)
    occ, tier = x["occ"], x["tier"]
    by = {"types": collections.Counter(), "tokens": collections.Counter()}
    for t, k in occ.items():
        by["types"][" | ".join(tier[t])] += 1
        by["tokens"][" | ".join(tier[t])] += k
    plain = plain_words(x, r490)
    where, off_accounts = collections.defaultdict(lambda: [0, 0]), 0
    for rid, i, t in x["slots"]:
        if t in plain:
            inside = in_an_entry(layer[rid]["transliteratedWords"], i, r490)
            where[t][0 if inside else 1] += 1
            off_accounts += not inside and layer[rid].get("support") not in ACCOUNTS
    count = lambda ts: [len(ts), sum(occ[t] for t in ts)]
    named = {t for t in plain if tier[t][1] == NAME_RULE}
    ever = {t for t, v in where.items() if v[0]}
    never = sorted(plain - ever, key=lambda t: (-occ[t], t))
    n_in = sum(v[0] for v in where.values())
    rest = [t for t in occ if tier[t][0] == "FUNCTION" and t not in plain]
    grounds = {"a '+' in the token": "logogram slot", "'-VS' in the token": "*NNN-VS",
               "a commodity sign beside other signs": "commodity slot", "a hand-made list": ""}
    why = {k: count([t for t in rest if (tier[t][1].startswith(head) if head else not tier[t][1].startswith(
        tuple(h for h in grounds.values() if h)))]) for k, head in grounds.items()}
    r490_types, r490_tokens = count([t for t in occ if tier[t][0] == "FUNCTION"])
    why["a later round's test"] = [final["types"]["FUNCTION"] - r490_types, final["tokens"]["FUNCTION"] - r490_tokens]
    heads = lambda t: {u for u in r490.norm(t).split("-") if u in r490.READ_LOGOGRAM_HEADS}
    for_ni = [t for t in rest if tier[t][1].startswith("commodity slot") and heads(t) == {"NI"}]
    y = tiers(baseline, r490)
    before = plain_words(y, r490)
    broken = [t for rec in layer.values() for t in rec.get("transliteratedWords") or []
              if not r490.is_structural(t) and damaged(t)]
    numerals = sum(map(r490.is_numeral, broken))
    return {"types": len(occ), "tokens": sum(occ.values()), "r572": final,
            "damaged_and_left_out": {"words": len(broken) - numerals, "numerals": numerals},
            "by_reason": {k: dict(v.most_common()) for k, v in by.items()},
            "plain_words": {
                "types": len(plain), "tokens": count(plain)[1], "by_the_name_rule": count(named),
                "for_the_syllable_ni": count(plain - named), "types_ever_in_an_entry": len(ever),
                "types_never": len(never), "tokens_in_an_entry": n_in, "tokens_elsewhere": count(plain)[1] - n_in,
                "tokens_elsewhere_and_on_no_document_of_account": off_accounts,
                "once_or_twice": count([t for t in plain if occ[t] <= 2]), "commonest_never_in_an_entry": never[:12],
                "on_the_baseline_corpus": [len(before), sum(y["occ"][t] for t in before)]},
            "rest_of_the_tier": {"types": final["types"]["FUNCTION"] - len(plain),
                                 "tokens": final["tokens"]["FUNCTION"] - count(plain)[1], "by_what_puts_it_there": why,
                                 "commodity_sign_is_the_syllable_ni": count(for_ni)}}


def read_tier(layer: dict, r490) -> dict:
    """Part 3: the READ words by R490's reasons; the words named but for the commodity signs."""
    x = tiers(layer, r490)
    out = collections.defaultdict(lambda: [0, 0, []])
    for t, (tier, why) in sorted(x["tier"].items()):
        if tier == "READ":
            out[why][0] += 1
            out[why][1] += x["occ"][t]
            if "logogram" not in why:
                out[why][2].append(t)
    return {why: {"types": a, "tokens": b, "words": c} for why, (a, b, c) in sorted(out.items())}


def name_rule_on_linear_b(lexicon: dict, name_slots: set, r490) -> dict:
    """Part 2, on {word: count} and the words that stand in a name slot at least once: R490's is_pn_shaped() on the word
    in capitals. A word's tokens are all its tokens, wherever they stand."""
    shaped = {w: n for w, n in lexicon.items() if r490.is_pn_shaped(w.upper())}
    common = [w for w in dict.fromkeys(VOCABULARY) if w in shaped]
    groups = {"in_a_name_slot_at_least_once": [w for w in shaped if w in name_slots],
              "in_no_name_slot": [w for w in shaped if w not in name_slots], "typed_common_words": common,
              "typed_common_words_in_a_name_slot": [w for w in common if w in name_slots]}
    total = sum(shaped.values())
    return {"words_of_the_lexicon": len(lexicon), "types": len(shaped), "tokens": total, **{
        k: {"types": len(ws), "tokens": sum(shaped[w] for w in ws), "types_pct": round(100 * len(ws) / len(shaped), 1),
            "tokens_pct": round(100 * sum(shaped[w] for w in ws) / total, 1)} for k, ws in groups.items()}}


# ------------------------------------------------------------------------------------------------ 4 to 6: the template
def entries(layer: dict, r478) -> list:
    """R478's content entries (its lines with a total word aside), with the commodity of a heading imputed as its main()
    does it."""
    out = []
    for rid, rec in layer.items():
        if r478.is_admin(rid, rec):
            es = r478.build_entries(rid, rec.get("transliteratedWords") or [])
            for i, e in enumerate(es):
                if "COM" not in e.slots and "PN" in e.slots and "NUM" in e.slots:
                    e.hoisted_com = r478.section_header_commodity(es, i)
            out += [e for e in es if "TOTAL" not in e.slots]
    return out


def orders(seqs: list, rank: dict) -> dict:
    """The pairs of different slots in entries of two or more, and the share of entries whose exact order three rules
    give: the template; 'the number last, the rest at random' (its expected share); all at random (its expected share).
    An entry that repeats a slot is in the exact order of no rule."""
    pairs, hit = collections.Counter(), collections.Counter()
    seqs = [s for s in seqs if len(set(s)) >= 2]
    for s in seqs:
        pairs.update((a, b) for a, b in itertools.combinations(s, 2) if a != b)
        if len(s) != len(set(s)):
            continue
        k = len(s)
        hit["template"] += s == sorted(s, key=rank.get)
        hit["random"] += F(1, math.factorial(k))
        hit["number_last"] += (F(1, math.factorial(k)) if "NUM" not in s else
                               F(1, math.factorial(k - 1)) if s[-1] == "NUM" else 0)
    good = lambda p: rank[p[0]] < rank[p[1]]
    rest = {p: n for p, n in pairs.items() if "NUM" not in p}
    n, m = sum(pairs.values()), sum(rest.values())
    return {"entries": len(seqs), "pairs": n, "C": sum(v for p, v in pairs.items() if good(p)) / n,
            "pairs_with_the_number": n - m, "pairs_without_it": m,
            "C_without_it": sum(v for p, v in rest.items() if good(p)) / m if m else None,
            "by_pair": {f"{a} {b}": v for (a, b), v in sorted(pairs.items())},
            "exact_order_pct": {r: round(100 * float(hit[r]) / len(seqs), 1)
                                for r in ("template", "number_last", "random")}}


def template(layer: dict, r478) -> dict:
    """Part 4: on the rows as they stand, and with the heading's commodity imputed (which sets it where the template has
    it)."""
    es = [e for e in entries(layer, r478) if not e.damaged]
    return {"raw": orders([r478.raw_slot_seq(e) for e in es], r478.CANON_IDX),
            "hoisted": orders([r478.hoisted_slot_seq(e) for e in es], r478.CANON_IDX)}


def without_the_rows(layer: dict, r478) -> dict:
    """Part 5: runs of tokens between two numerals of a document (the run before the first numeral, which holds the
    heading, aside; a run with a damaged token aside)."""
    n = collections.Counter()
    for rid, rec in layer.items():
        if not r478.is_admin(rid, rec):
            continue
        runs, run = [], []
        for t in rec.get("transliteratedWords") or []:
            if r478.is_punct(t):
                continue
            kind = "DAMAGED" if damaged(t) else r478.tok_type(t)
            if kind == "NUM":
                runs.append(run)
                run = []
            else:
                run.append(kind)
        for run in (r for r in runs[1:] if "DAMAGED" not in r):
            n.update(itertools.combinations(run, 2))
    return {"word_before_logogram": n[("PN", "COM")], "word_after_logogram": n[("COM", "PN")],
            "numbered_sign_before_logogram": n[("CLF", "COM")], "numbered_sign_after_logogram": n[("COM", "CLF")]}


def order_on_the_drawings(layer: dict, r478, sign_map: dict) -> dict:
    """Part 6: neighbouring tokens of one row whose signs have boxes on the drawing: the later one to the right of the
    earlier one's last sign, on a lower line, or neither. A map whose words are not as many as the record's tokens is
    left out."""
    n, against, used = collections.Counter(), [], 0
    for image, boxes in sorted(sign_map.items()):
        rid = image[:-len("-Facsimile")]
        if not image.endswith("-Facsimile") or rid not in layer or not r478.is_admin(rid, layer[rid]):
            continue
        row, tokens = 0, []
        for t in layer[rid].get("transliteratedWords") or []:
            if t == "\n":
                row += 1
            else:
                tokens.append((row, t))
        if len({b["word"] for b in boxes}) != len(tokens):
            continue
        used += 1
        at = collections.defaultdict(list)
        for b in boxes:
            c = b["coords"]
            if c:
                at[int(b["word"])].append((c["x"] + c["width"] / 2, c["y"] + c["height"] / 2, c["height"]))
        for a, b in itertools.pairwise(sorted(at)):
            if tokens[a][0] != tokens[b][0]:
                continue
            (x1, y1, h1), (x2, y2, h2) = at[a][-1], at[b][0]
            where = "lower_line" if y2 - y1 > 0.45 * min(h1, h2) else "to_the_right" if x2 > x1 else "neither"
            n[where] += 1
            if where == "neither":
                against.append(f"{rid} {tokens[a][1]} {tokens[b][1]}")
    return {"drawings": used, **{k: n[k] for k in ("to_the_right", "lower_line", "neither")}, "which_neither": against}


# ------------------------------------------------------------------------------------------------------ 7: the typology
def linear_b_documents(path: str, r411) -> list:
    """The words of each document of linearb.xyz's data as R411 takes tokens: lists of signs, without broken words."""
    src = Path(path).read_text(encoding="utf-8")
    docs = dict(json.loads(re.sub(r",(\s*[\]}])", r"\1", src[src.index("["):src.rindex("]") + 1])))
    sub = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
    out = []
    for name in sorted(docs):
        words = ["-".join(p.upper().translate(sub) for p in t.split("-")) for t in docs[name]["transliteratedWords"]
                 if re.fullmatch(r"[a-z][a-z0-9]*(-[a-z][a-z0-9]*)*", t)]
        words = [r411.token_to_signs(u) for u in words if r411.classify_entry(u) == "TOKEN"]
        if words:
            out.append(words)
    return out


def information_gap(words: list, seed: int = SEED) -> float:
    """The mutual information of neighbouring signs inside words of two signs or more, less its mean when all their
    signs are shuffled over the same word lengths."""
    words = [w for w in words if len(w) >= 2]

    def mi(ws: list) -> float:
        joint = collections.Counter(p for w in ws for p in itertools.pairwise(w))
        left, right, n = collections.Counter(), collections.Counter(), sum(joint.values())
        for (a, b), c in joint.items():
            left[a] += c
            right[b] += c
        return sum(c / n * math.log2(c * n / (left[a] * right[b])) for (a, b), c in sorted(joint.items()))

    rng, total = random.Random(seed), 0.0
    pool = [s for w in words for s in w]
    for _ in range(SHUFFLES):
        rng.shuffle(pool)
        it = iter(pool)
        total += mi([[next(it) for _ in w] for w in words])
    return mi(words) - total / SHUFFLES


def r411_types(words: list, r411) -> dict:
    """R411's own main() on another list of words: its tally, the type or types that lead it, and the verdict line that
    it prints. Its results file goes to a temporary folder."""
    keep = (r411.load_lina_tokens, r411.OUT_PATH, sys.stdout)
    with tempfile.TemporaryDirectory() as tmp:
        r411.load_lina_tokens, r411.OUT_PATH = (lambda: (words, 0)), str(Path(tmp) / "r411.txt")
        r411._LINES.clear()
        sys.stdout = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
        try:
            r411.main()
        finally:
            r411.load_lina_tokens, r411.OUT_PATH, sys.stdout = keep
    text = "\n".join(r411._LINES)
    points = re.search(r"Tally: agglutinative=(\S+)\s+fusional=(\S+)\s+isolating=(\S+)", text).groups()
    tally = dict(zip(("agglutinative", "fusional", "isolating"), map(float, points)))
    return {"words": len(words), "mean_length": round(sum(map(len, words)) / len(words), 2),
            "single_signs": sum(len(w) == 1 for w in words), "tally": tally,
            "leads": [k for k, v in tally.items() if v == max(tally.values())],
            "printed_verdict": re.search(r"PRIMARY VERDICT : (.+)", text).group(1).strip(),
            "information_gap": round(information_gap(words), 2)}


def typology(r411, lb_docs: list) -> dict:
    """Part 7."""
    r411.INSCR_PATH = str(CURRENT)
    la, _ = r411.load_lina_tokens()
    words = lambda ws: [w for w in ws if len(w) >= 2]
    out = {"Linear A, as R411 takes it": r411_types(la, r411),
           "Linear A, without the single signs": r411_types(words(la), r411)}
    for d in range(DRAWS):
        order = lb_docs[:]
        random.Random(SEED + d).shuffle(order)
        got: list = []
        for doc in order:
            if len(got) >= len(la):
                break
            got += doc
        out[f"Linear B, draw {d + 1}"] = r411_types(got, r411)
        out[f"Linear B, draw {d + 1}, without the single signs"] = r411_types(words(got)[:len(words(la))], r411)
    return out


# ----------------------------------------------------------------------------------------------------- 8, 9: fractions
def fraction_labels(layer: dict) -> dict:
    """{signs of one token: {the site's label: tokens}}, break marks aside."""
    out = collections.defaultdict(collections.Counter)
    for rec in layer.values():
        for g, t in zip(rec.get("words") or [], rec.get("transliteratedWords") or []):
            s = g.replace(LACUNA, "")
            if s and all(0x10740 <= ord(c) <= 0x10755 for c in s):
                out[" ".join(SIGN[ord(c) - 0x10740] for c in s)][t.strip("[]")] += 1
    return {k: dict(v.most_common()) for k, v in sorted(out.items())}


def site_values(labels: dict) -> dict:
    """The value of the site's commonest label of each sign that stands alone (none where the label is the glyph)."""
    return {s: LABEL[next(iter(v))] for s, v in labels.items() if " " not in s and next(iter(v)) in LABEL}


def fraction_relations(labels: dict) -> list:
    """Part 8: the combinations of signs that the site labels with one number, beside the sum of its labels."""
    values, out = site_values(labels), []
    for k, v in labels.items():
        label = next(iter(v))
        if " " in k and label in LABEL:
            parts = k.split()
            total = sum(values[p] for p in parts) if all(p in values for p in parts) else None
            out.append({"signs": k, "label": str(LABEL[label]), "tokens": sum(v.values()),
                        "sum_of_the_sites_labels": None if total is None else str(total),
                        "is_that_sum": None if total is None else total == LABEL[label]})
    return out


def fraction_order(layer: dict, systems: dict) -> dict:
    """Part 9: neighbouring fraction signs of one number (fraction tokens that follow each other in a row), no broken
    glyph between them: the pairs in their written order, and for each system how many fall, stay equal or rise."""
    pairs, where = collections.Counter(), collections.defaultdict(list)
    for rid, rec in layer.items():
        run: list = []
        for g in (rec.get("words") or []) + ["\n"]:
            if g and all(0x10740 <= ord(c) <= 0x10755 or c == LACUNA for c in g):
                run += g
                continue
            for a, b in itertools.pairwise(run):
                if LACUNA not in (a, b):
                    p = (SIGN[ord(a) - 0x10740], SIGN[ord(b) - 0x10740])
                    pairs[p] += 1
                    where[p].append(rid)
            run = []
    out = {"pairs": sum(pairs.values()), "kinds": len(pairs), "of_two_signs": {f"{a} {b}": n for (a, b), n in sorted(
        pairs.items()) if a != b}, "in_both_orders": sorted(f"{a} {b}" for a, b in pairs if a < b and (b, a) in pairs)}
    for name, val in systems.items():
        c, rising = collections.Counter(), []
        for (a, b), n in sorted(pairs.items()):
            if a != b and a in val and b in val:
                k = "falling" if val[a] > val[b] else "equal" if val[a] == val[b] else "rising"
                c[k] += n
                if k == "rising":
                    rising.append(f"{a} {val[a]} then {b} {val[b]}: {', '.join(where[(a, b)])}")
        out[name] = {**{k: c[k] for k in ("falling", "equal", "rising")}, "which_rising": rising}
    return out


# ------------------------------------------------------------------------------- 10, 11: the written sums, the ceiling
def written_sums(layer: dict, r475, r490) -> dict:
    """Part 10: {place: {"as_r475_counts": the groups' sums, "with_its_gaps_closed": the same with the three gaps
    closed, "largest": the ten largest sums over every sign as R475 counts, with their sites and their largest
    document}}."""
    places = ("Haghia Triada", "elsewhere", "together")
    ways = {w: {p: collections.Counter() for p in places} for w in ("as_r475_counts", "with_its_gaps_closed")}
    sites: dict = {p: collections.defaultdict(collections.Counter) for p in places}
    documents: dict = {p: collections.defaultdict(collections.Counter) for p in places}

    def sign(t: str, closed: bool):
        head = r475.commodity_of(t)
        if not closed:
            return head
        if ANIMAL.match(t):
            return "animals" if ANIMAL.fullmatch(t) else None           # '*21F-TU-NE' and a broken '*21F[' are words
        known = {**HEADS, **MORE_HEADS}
        if head not in known and "+" in t:
            head = next((u for u in re.split(r"[+\-]", t.strip("[]")) if u in known), head)
        return known.get(head, head)

    for rid, rec in layer.items():
        words, glyphs = rec.get("transliteratedWords") or [], rec.get("words") or []
        if not r475.is_admin(rid, rec) or len(words) != len(glyphs):
            continue
        site = rec.get("site")
        here = ("Haghia Triada" if site == "Haghia Triada" else "elsewhere", "together")
        for way, sums in ways.items():
            closed, heading = way == "with_its_gaps_closed", None
            for row in r475.split_lines(words, glyphs):
                signs = [x for x in (sign(t, closed) for t, _ in row) if x]
                first, (number, counted, _) = r475.line_head(row), r475.line_int_and_damage(row)
                counted = counted or closed and any(r490.is_numeral(t) and not r490.is_structural(t) for t, _ in row)
                if first in r475.TOTAL_WORDS:
                    heading = None
                elif not counted:
                    heading = signs[0] if signs else heading
                elif signs or heading:
                    x = signs[0] if signs else heading
                    for place in here:
                        sums[place][x] += number or 0
                        if not closed:
                            sites[place][x][site] += number
                            documents[place][x][rid] += number
    down = lambda c: [[k, n] for k, n in sorted(c.items(), key=lambda x: (-x[1], x[0]))]
    out = {}
    for p in places:
        coded, groups = ways["as_r475_counts"][p], dict.fromkeys(HEADS.values(), 0)
        for head, group in HEADS.items():
            groups[group] += coded[head]
        out[p] = {"as_r475_counts": down(groups),
                  "with_its_gaps_closed": down({g: ways["with_its_gaps_closed"][p][g] for g in groups}),
                  "largest": [{"sign": h, "sum": n, "sites": dict(sites[p][h].most_common()),
                               "largest_document": list(documents[p][h].most_common(1)[0])}
                              for h, n in down(coded)[:10]]}
    return out


def ceiling(tier: dict, r745: dict) -> dict:
    """Part 11: R572's wall (opaque types of one or two occurrences) as R745 computed it on R743's layer, the plain
    words of one or two occurrences on this corpus, and the share that is left with both in the wall."""
    info = next(r for r in r745["rows"] if r["id"] == "C14")["info"]
    types, tokens = tier["plain_words"]["once_or_twice"]
    left = lambda all_, *walls: round(100 * (all_ - sum(walls)) / all_, 1)
    return {"wall_of_r572": [info["floor_types"], info["floor_tokens"]], "plain_words_once_or_twice": [types, tokens],
            "left_by_r572s_wall_pct": [left(info["types"], info["floor_types"]),
                                       left(info["tokens"], info["floor_tokens"])],
            "left_with_both_pct": [left(tier["types"], info["floor_types"], types),
                                   left(tier["tokens"], info["floor_tokens"], tokens)]}


# --------------------------------------------------------------------------------------------- 12, 13: the hands, HT 8
def hands(layer: dict) -> dict:
    """Part 12: the scribe field of the nodules HT Wa 1001 and higher. '10' is what the digital text has for GORILA V's
    hands 100 to 106: it is one name here for several hands."""
    of, text = {}, {}
    for rid, rec in layer.items():
        m, h = re.fullmatch(r"HTWa(\d+)", rid), re.fullmatch(r"HT Wa Scribe (\d+)", rec.get("scribe") or "")
        if m and h:
            of[int(m.group(1))] = int(h.group(1))
            text[int(m.group(1))] = " ".join(t for t in rec["transliteratedWords"] if t != "\n")

    def texts(nodules) -> dict:
        out: dict = collections.defaultdict(collections.Counter)
        for n in nodules:
            out[of[n]][text[n]] += 1
        return out

    wrong = [n for n in of if n in NO_HAND_IN_PRINT]
    all_, sound = texts(of), texts([n for n in of if n not in wrong])
    several = lambda x: {str(h): dict(c) for h, c in sorted(x.items()) if len(c) > 1}
    return {"nodules_with_a_hand": len(of), "hands": len(all_), "hands_with_several_texts": several(all_),
            "entries_that_the_printed_table_has_not": wrong,
            "of_these_the_hand_stands_100_higher_too": [n for n in wrong if of.get(n + 100) == of[n]],
            "hands_with_several_texts_without_them": several(sound),
            "nodules_with_a_hand_cut_to_10": sum(h == 10 for h in of.values())}


def ht_8(layer: dict) -> dict:
    """Part 13: HT 8 writes 10 at its head and 5 under the rule on its other face. The numbers of the two lists, summed
    with the site's values of the fraction signs, and the running sums of the second."""
    lists: list = [[]]
    for face in ("HT8a", "HT8b"):
        for t in layer[face]["transliteratedWords"]:
            if t == "\u2014":
                lists.append([])
            elif t.isdecimal() or t in LABEL:
                lists[-1].append(F(int(t)) if t.isdecimal() else LABEL[t])
    return {"headings": [str(x[0]) for x in lists], "sums_of_the_rest": [str(sum(x[1:])) for x in lists],
            "running_sums_of_the_second_list": list(map(str, itertools.accumulate(lists[1][1:])))}


# --------------------------------------------------------------------------------------------------------------- report
def d1(report: dict) -> dict:
    """R572's final tiers on the current corpus, from R712's committed diagnostic D1."""
    return report["post_hoc"]["D1_coverage_actual_denominators"]


def build(layer: dict, old: dict | None) -> dict:
    """The whole report. The two parts with a local input are taken from the report on disk (`old`) where the input is
    missing and that report was made on this layer; 'kept' says so."""
    r490, r478, r475 = (_load(f"{name[:4]}_for_r747", f"analysis/{name}.py") for name in (
        "r490_decipherment_scorecard", "r478_admin_entry_template", "r475_numeral_scale_economy"))
    baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
    final = final_tiers(json.loads(R712_REPORT.read_text(encoding="utf-8")))
    sha = hashlib.sha256(CURRENT.read_bytes()).hexdigest()
    tsv = lambda name: list(csv.DictReader(io.StringIO((ZOLDEN / name).read_text(encoding="utf-8")), delimiter="\t"))
    tier = function_tier(layer, r490, final, baseline)
    labels = fraction_labels(layer)
    out = {"round": "r747", "post_hoc": True, "layer_sha256": sha,
           "function_tier": tier, "read_tier": read_tier(layer, r490),
           "name_rule_on_linear_b": name_rule_on_linear_b({r["word"]: int(r["count"]) for r in tsv("lb_lexicon.tsv")},
                                                          {r["word"] for r in tsv("lb_name_slots.tsv")}, r490),
           "template": template(layer, r478), "without_the_rows": without_the_rows(layer, r478),
           "written_sums": written_sums(layer, r475, r490),
           "ceiling": ceiling(tier, json.loads(R745_REPORT.read_text(encoding="utf-8"))),
           "hands": hands(layer), "ht_8": ht_8(layer),
           "fraction_labels": labels, "fraction_relations": fraction_relations(labels),
           "fraction_order": fraction_order(layer, {"the_sites_values": site_values(labels),
                                                    "the_published_values": PUBLISHED,
                                                    "with_the_doubtful_ones": DOUBTFUL})}
    kept, same = {}, bool(old) and old.get("layer_sha256") == sha
    maps = Path(READER) / "items_image_map.json" if READER else None
    if maps is not None and maps.is_file():
        out["order_on_the_drawings"] = order_on_the_drawings(layer, r478, json.loads(maps.read_text(encoding="utf-8")))
    else:
        out["order_on_the_drawings"] = old.get("order_on_the_drawings") if same else None
        kept["order_on_the_drawings"] = same
    if LB_JS and Path(LB_JS).is_file():
        r411 = _load("r411_for_r747", "analysis/r411_information_theoretic_typology.py")
        out["typology"] = typology(r411, linear_b_documents(LB_JS, r411))
        out["linear_b_source_sha256"] = hashlib.sha256(Path(LB_JS).read_bytes()).hexdigest()
    else:
        out["typology"] = old.get("typology") if same else None
        out["linear_b_source_sha256"] = old.get("linear_b_source_sha256") if same else None
        kept["typology"] = same
    out["kept_from_the_report_on_disk"] = kept
    return json.loads(json.dumps(out, ensure_ascii=False))


def final_tiers(report: dict) -> dict:
    """R572's counts on the current corpus from R712's committed diagnostics: D1 (the tiers) and D6 (the residue)."""
    d, d6 = d1(report), report["post_hoc"]["D6_residue_own_core"]["current"]
    out = {k: {"READ": d[k]["read"], "FUNCTION": d[k]["function"], "OPAQUE": d[k]["opaque"], "all": d[k]["total"]}
           for k in ("types", "tokens")}
    return {**out, "everything_written": d6["everything_written"], "open_and_opaque": d6["residue"]}


def shares(r: dict) -> dict:
    """What the documents say after this round, as [count, per cent]: the words read; those that a compound, a list or a
    later round's test assigns to a class; the plain words that stand in a counted entry and those that stand elsewhere;
    the opaque ones. By types (a word stands in an entry if one of its tokens does), by tokens, and for everything
    written and not damaged, with the numerals."""
    n, f = r["plain_words"], r["r572"]
    out = {}
    for k, inside, outside in (("types", "types_ever_in_an_entry", "types_never"),
                               ("tokens", "tokens_in_an_entry", "tokens_elsewhere")):
        out[k] = {"read": f[k]["READ"], "assigned_to_a_class": r["rest_of_the_tier"][k],
                  "plain_words_in_an_entry": n[inside], "plain_words_elsewhere": n[outside],
                  "opaque": f[k]["OPAQUE"]}
    out["everything_written"] = {"numerals": f["everything_written"] - f["tokens"]["all"], **out["tokens"]}
    for k, total in (("types", f["types"]["all"]), ("tokens", f["tokens"]["all"]),
                     ("everything_written", f["everything_written"])):
        if sum(out[k].values()) != total:
            raise SystemExit(f"R747: the parts of the {k} are not the whole: {out[k]} against {total}")
        out[k] = {part: [c, round(100 * c / total, 1)] for part, c in out[k].items()}
    return out


def results_lines(d: dict) -> list:
    ft, n, s = d["function_tier"], d["function_tier"]["plain_words"], d["shares"]
    f, rest = ft["r572"], ft["rest_of_the_tier"]
    pair = lambda x: f"{x[0]} types, {x[1]} tokens"
    out = ["R747 -- THE HEADLINE CLAIMS READ AGAIN: WHAT EACH NUMBER RESTS ON (post hoc)",
           f"corpus: the current layer, sha256 {d['layer_sha256'][:16]}...", "",
           "1. THE TIER 'FUNCTION-ASSIGNED' (R490's rules, R572's counts)",
           f"   types {f['types']['all']}: READ {f['types']['READ']}, FUNCTION {f['types']['FUNCTION']}, OPAQUE "
           f"{f['types']['OPAQUE']}; tokens {f['tokens']['all']}: {f['tokens']['READ']} / {f['tokens']['FUNCTION']} / "
           f"{f['tokens']['OPAQUE']}",
           f"   plain words (two or more plain signs, unread, names or not), in the tier for their spelling alone: "
           f"{pair([n['types'], n['tokens']])}",
           f"      by the rule '{NAME_RULE}': {pair(n['by_the_name_rule'])}; for the syllable NI in them, taken for "
           f"the sign of figs: {pair(n['for_the_syllable_ni'])}",
           f"   {n['types_ever_in_an_entry']} of the types stand at least once in a counted entry and "
           f"{n['types_never']} never; {n['tokens_in_an_entry']} of the tokens do and {n['tokens_elsewhere']} do not, "
           f"{n['tokens_elsewhere_and_on_no_document_of_account']} of these on sealings, vessels and the like",
           f"   the commonest that never do: {', '.join(n['commonest_never_in_an_entry'])}",
           f"   plain words that occur once or twice: {pair(n['once_or_twice'])}; plain words of the baseline corpus: "
           f"{pair(n['on_the_baseline_corpus'])}",
           f"   the rest of the tier: {pair([rest['types'], rest['tokens']])}; put there by "
           + "; ".join(f"{k}: {pair(v)}" for k, v in rest["by_what_puts_it_there"].items())
           + f" (for {pair(rest['commodity_sign_is_the_syllable_ni'])} the commodity sign is the syllable NI again)",
           *(f"   {title}: " + ", ".join(f"{p.replace('_', ' ')} {c} ({pct}%)" for p, (c, pct) in s[k].items())
             for k, title in (("types", "the types"), ("tokens", "the tokens"),
                              ("everything_written", "everything written and not damaged "
                                                     f"({f['everything_written']} tokens)"))),
           f"   (of the opaque tokens {f['open_and_opaque']} are R572's open and opaque residue, R712's D6; "
           f"{ft['damaged_and_left_out']['words']} words and {ft['damaged_and_left_out']['numerals']} numerals are "
           f"damaged and left out)",
           "   R490's reasons (types / tokens):"]
    out += [f"      {c:4d} / {ft['by_reason']['tokens'][k]:4d}  {k}" for k, c in ft["by_reason"]["types"].items()]
    b = d["name_rule_on_linear_b"]
    out += ["", "2. THE NAME RULE ON LINEAR B (the committed tables of the Zolden layer)",
            f"   of {b['words_of_the_lexicon']} words the rule calls {b['types']} names, with {b['tokens']} tokens"]
    out += [f"   {k.replace('_', ' ')}: {b[k]['types']} types ({b[k]['types_pct']}%), {b[k]['tokens']} tokens "
            f"({b[k]['tokens_pct']}%)" for k in ("in_a_name_slot_at_least_once", "in_no_name_slot",
                                                "typed_common_words", "typed_common_words_in_a_name_slot")]
    out += ["", "3. THE TIER 'READ'"]
    out += [f"   {why}: {v['types']} types, {v['tokens']} tokens"
            + (f" ({', '.join(v['words'])})" if v["words"] else "") for why, v in d["read_tier"].items()]
    out += ["", "4. THE ENTRY TEMPLATE PN < CLF < COM < NUM (R478's slots and pairs)"]
    for k, v in d["template"].items():
        x = v["exact_order_pct"]
        out.append(f"   {k}: {v['entries']} entries, {v['pairs']} pairs, C {v['C']:.4f}; "
                   f"{v['pairs_with_the_number']} pairs ({100 * v['pairs_with_the_number'] / v['pairs']:.0f}%) hold "
                   f"the number; the {v['pairs_without_it']} others C {v['C_without_it']:.3f} ("
                   + ", ".join(f"{a} {n}" for a, n in v["by_pair"].items() if "NUM" not in a) + "); exact order: the "
                   f"template {x['template']}%, the number last and the rest at random {x['number_last']}%, all at "
                   f"random {x['random']}%")
    r = d["without_the_rows"]
    out += ["", "5. THE SAME WITHOUT THE EDITORS' ROWS (runs between two numerals)",
            f"   word before logogram {r['word_before_logogram']}, after {r['word_after_logogram']}; numbered sign "
            f"before logogram {r['numbered_sign_before_logogram']}, after {r['numbered_sign_after_logogram']}", "",
            "6. THE ORDER ON THE DRAWINGS (lineara.xyz's sign boxes)"]
    o = d["order_on_the_drawings"]
    out.append("   the maps are not at hand" if o is None else
               f"   neighbours in one row on {o['drawings']} drawings: the later one to the right {o['to_the_right']}, "
               f"on a lower line {o['lower_line']}, neither {o['neither']} ({'; '.join(o['which_neither'])})")
    out += ["", "7. R411'S TYPING ON KNOWN ANSWERS (its own main() on other lists of words)"]
    if d["typology"] is None:
        out.append("   linearb.xyz's data are not at hand")
    else:
        said = collections.Counter(v["printed_verdict"] for v in d["typology"].values())
        out.append("   its printed 'PRIMARY VERDICT' for these lists: "
                   + "; ".join(f"'{t}' ({n} of {len(d['typology'])})" for t, n in said.items()))
        out += [f"   {k}: {' = '.join(v['leads'])} (" + ", ".join(f"{t} {n}" for t, n in v["tally"].items())
                + f"); {v['words']} words, mean length {v['mean_length']}, single signs {v['single_signs']}; "
                f"information gap {v['information_gap']:.2f} bits" for k, v in d["typology"].items()]
    out += ["", "8. THE RELATIONS THAT 'PIN' THE FRACTION SIGN READ 1/8 (R507)"]
    out += [f"   {x['signs']}: the site's label {x['label']} ({x['tokens']} tokens); the sum of the site's labels of "
            f"the two signs: {x['sum_of_the_sites_labels'] or 'one of them has no label'}"
            for x in d["fraction_relations"]]
    o = d["fraction_order"]
    out += ["", "9. THE ORDER OF THE FRACTION SIGNS IN ONE NUMBER",
            f"   {o['pairs']} neighbouring pairs of {o['kinds']} kinds; kinds in both orders: "
            f"{', '.join(o['in_both_orders']) or 'none'}",
            "   " + ", ".join(f"{k} {v}" for k, v in o["of_two_signs"].items())]
    out += [f"   {name}: falling {o[k]['falling']}, equal {o[k]['equal']}, rising {o[k]['rising']}"
            + (f" ({'; '.join(o[k]['which_rising'])})" if o[k]["which_rising"] else "")
            for k, name in (("the_sites_values", "the site's values"), ("the_published_values", "the published values"),
                            ("with_the_doubtful_ones", "the published values, two doubtful ones among them"))]
    out += ["", "10. THE SUMS OF THE NUMBERS WRITTEN WITH EACH COMMODITY (in the documents that R475 takes)"]
    for place, v in d["written_sums"].items():
        out += [f"   {place}, as R475 counts: " + " > ".join(f"{g} {n}" for g, n in v["as_r475_counts"]),
                "      with a row of a fraction alone as an entry, '+' compounds read and the animals' numbered signs: "
                + " > ".join(f"{g} {n}" for g, n in v["with_its_gaps_closed"]),
                "      over every sign, as R475 counts: " + ", ".join(
                    f"{x['sign']} {x['sum']} ({'/'.join(list(x['sites'])[:3])}{' and others' * (len(x['sites']) > 3)}; "
                    f"{x['largest_document'][0]} {x['largest_document'][1]})" for x in v["largest"])]
    c = d["ceiling"]
    out += ["", "11. THE 'REACHABLE CEILING' (R572)",
            f"   its wall, the opaque types of one or two occurrences (R745, on R743's layer): "
            f"{pair(c['wall_of_r572'])}; it leaves {c['left_by_r572s_wall_pct'][0]}% of the types and "
            f"{c['left_by_r572s_wall_pct'][1]}% of the tokens",
            f"   plain words of one or two occurrences on this corpus: {pair(c['plain_words_once_or_twice'])}; with "
            f"them in the wall about {c['left_with_both_pct'][0]}% of the types and {c['left_with_both_pct'][1]}% of "
            f"the tokens"]
    h = d["hands"]
    out += ["", "12. THE HANDS OF THE NODULES OF HAGHIA TRIADA (the scribe field; the hands are Godart's, GORILA V)",
            f"   {h['nodules_with_a_hand']} nodules have a hand, of {h['hands']} hands; hands with more than one text: "
            + "; ".join(f"{k} ({', '.join(f'{t} {n}' for t, n in v.items())})"
                        for k, v in h["hands_with_several_texts"].items()),
            "   entries that GORILA V has not: HT Wa "
            + ", ".join(map(str, h["entries_that_the_printed_table_has_not"])) + "; the same hand stands 100 numbers "
            "higher, where it belongs, for " + ", ".join(map(str, h["of_these_the_hand_stands_100_higher_too"])),
            "   without them more than one text: " + ("; ".join(f"{k} ({', '.join(v)})" for k, v in h[
                "hands_with_several_texts_without_them"].items()) or "no hand"),
            f"   nodules with GORILA V's hands 100 to 106, which the digital text cuts to '10': "
            f"{h['nodules_with_a_hand_cut_to_10']}"]
    h = d["ht_8"]
    out += ["", "13. HT 8, TWO LISTS WITH A NUMBER AT THE HEAD (the site's values of the fraction signs)",
            f"   headings {h['headings'][0]} and {h['headings'][1]}; the numbers under them sum to "
            f"{h['sums_of_the_rest'][0]} and {h['sums_of_the_rest'][1]}; the second list entry by entry: "
            f"{', '.join(h['running_sums_of_the_second_list'])}"]
    out += ["", "No status of R712 or R745 is re-issued: a status says that a number comes out again, and these do."]
    return out


def main() -> dict:
    old = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else None
    d = build(json.loads(CURRENT.read_text(encoding="utf-8")), old)
    d["shares"] = shares(d["function_tier"])
    lines = results_lines(d)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))
    return d


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
