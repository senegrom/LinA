"""
R749 -- THE SEALS BEHIND THE SIGNS: DOES THE SIGN ON A NODULE NAME THE SEAL'S OWNER? (R567's prediction P2, settled)
===================================================================================================================

Why. R567 read KU, KA, RO and ZE, four of the common signs on the nodules of Haghia Triada, as tags of an office or a
category, and R572 added SI. Neither knew the seals, and R567 left a prediction for the day when they would be joined:
"single-sign tags will show MANY distinct seal types per tag (>= 5x the 1-2 of the person-head blocks
DA-KA/I-RA2/SI-KA). BREAKER: 1-2 seals per big tag -- would resurrect the person reading". The seals were at hand all
the time: J. Younger's commentary, which lineara.xyz carries, gives under nearly every nodule "seal impression: AT n"
(n after D. Levi, 1926). D. Bourdeau joined them with the digital text in October 2026 and saw what follows from it
(issue 15 at mwenge/lineara.xyz); J. Weingarten's groups of 1987 rest on such a join in print. This round makes it again
with its own reader and asks the project's own questions of it. Post hoc: P2 was written before the project had joined
the seals; everything else was chosen with the table in view.

What is done, on the texts of the current corpus and the seals of Younger's last page (capture of 2023).
1. join(): the seal of each nodule. The page is read entry by entry ("HT Wa a-b (museum numbers) ... seal impression:
   AT n"). Left out are two nodules (1021bis, with three seals, and the joined 1845+1733), those without a seal on the
   page, those without a readable text (the corpus has nothing or the mark of a lost sign), and five that the page
   heads "HT We", its class for another kind of sealing. An entry is one text under one seal with neighbouring numbers:
   the nodules of one entry are hardly independent, so what is tested is tested on entries as well.
2. P2 as it was written: the number of seals of each sign, against five times that of the words. Younger's page gives
   five of Levi's numbers (3, 5, 6, 32, 122) one number in the later catalogue (CMS II, 6 no. 13). That is a slip of
   the page (two entries of AT 32 still end in a stray 2, which leads back to no. 132); as a precaution the seals are
   counted a second time with these five as one. Where an entry gives a catalogue number that is not that of the other
   entries of its seal (odd_entries()), the seal's own number is taken.
3. The same at equal numbers. A sign on 147 nodules has more seals than a word on six for its number alone. So as many
   nodules as each word has are drawn from each sign (DRAWS times): the mean number of seals, and how often there are
   as few as the word has.
4. owner(): could the sign name the owner of the seal? Then a seal would go with one sign. The nodules that do not
   carry the commonest text of their seal are counted; so are the texts on the seal that has the most.
5. together(): do seal and sign go together at all? The mutual information of the two, against texts dealt anew over
   the entries (SHUFFLES times); and which signs share their seals (the overlap of two signs: the sum over the seals of
   the smaller of their two shares).

What it cannot show. A sign that does not name the owner of the seal may still name a person: one who gives, receives or
answers, or one who used the seal of an office that passed through several hands. The seals say nothing of that. And
three words on one seal cannot all name its owner, but one of them could. The seal numbers are Levi's and Younger's; the
museum numbers that Younger gives go with one seal each, which is counted here (most of them stand in one entry only),
but they are his source as well and no second witness.

Input: LINA_R736_INPUTS, the folder that holds younger_pages/HTtexts_wayback_2023_last.html (not committed).
"""
from __future__ import annotations

import collections
import hashlib
import html
import json
import math
import os
import random
import re
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CURRENT = ROOT / "data" / "corpus_current" / "linear_a_current.json"
PAGE = Path("younger_pages") / "HTtexts_wayback_2023_last.html"
PAGE_SHA256 = "5768f1bddca5b81ee8e8e041bf9fda0af0a5a7be9b5e3ad9a1d3fc8e1b71df92"
OUT_JSON = ROOT / "reports" / "r749" / "seals_of_the_nodules.json"
OUT_RESULTS = ROOT / "analysis" / "r749_seals_of_the_nodules_results.txt"
SEED, DRAWS, SHUFFLES = 74920261222, 20000, 2000
TARGETS = ("KU", "KA", "RO", "ZE")                                              # R567's four; SI is R572's
SIGNS = ("*301", "KU", "KA", "RO", "SI", "ZE", "TE", "I", "TA")               # the signs on ten nodules or more
WORDS = ("DA-KA", "I-RA₂", "SI-KA")                                        # R567's "person-head blocks"
ONE_IN_CMS = ("3", "5", "6", "32", "122")                 # Levi's numbers that the page gives as CMS II, 6 no. 13
LOST = "\U0001076b"                                                           # the corpus's mark of a lost sign
SEAL = r"seal impressions?(?: \(Hallager\))?:\s*AT\s*(\d+)(?:\s*\(= CMS II, 6 no\. (\d+))?"


def read_page(raw: bytes) -> list:
    """[(numbers, museum number, seal or None, its number in CMS II, 6 or None)] of the entries 'HT Wa a-b'."""
    src = raw.decode("cp1252", "replace")
    heads = [(m.start(), m.group(1)) for m in re.finditer(r"<B>\s*HT\s+Wa\s+([0-9][0-9\-,\s]*?)\s*</B>", src, re.I)]
    stops = sorted([m.start() for m in re.finditer(r"<DT>", src)] + [p for p, _ in heads] + [len(src)])
    out = []
    for p, number in heads:
        q = next(x for x in stops if x > p)
        body = " ".join(html.unescape(re.sub(r"<[A-Za-z/!][^>]*>", " ", src[p:q])).split())
        numbers = []
        for a, b in re.findall(r"(\d{4})(?:\s*-\s*(\d{4}))?", number):
            numbers += range(int(a), int(b or a) + 1)
        seals = re.findall(SEAL, body)
        if len(seals) > 1:
            raise ValueError(f"HT Wa {number}: more than one seal {sorted(seals)}")
        museum = re.search(r"\(\s*HMs?\s+(\d+)", body)
        seal, cms = seals[0] if seals else (None, None)
        out.append((tuple(numbers), museum.group(1) if museum else None, seal, cms or None))
    return out


def odd_entries(entries: list) -> list:
    """The entries whose number in CMS II, 6 is not the one that most entries of their seal have."""
    per = collections.defaultdict(collections.Counter)
    for _, _, seal, cms in entries:
        if seal and cms:
            per[seal][cms] += 1
    own = {s: c.most_common(1)[0][0] for s, c in per.items()}
    return [{"HT Wa": list(n), "seal": s, "described as CMS II, 6 no.": c, "the seal's own": own[s]}
            for n, _, s, c in entries if s and c and c != own[s]]


def join(entries: list, layer: dict) -> tuple[list, dict]:
    """The nodules that have both: [(number, entry, text, seal)], and what was left out, each nodule once."""
    text = {int(r[4:]): " ".join(t for t in x["transliteratedWords"] if t != "\n") for r, x in layer.items()
            if re.fullmatch(r"HTWa\d{4}", r)}
    where = {n: (i, seal) for i, (numbers, _, seal, _) in enumerate(entries) for n in numbers}
    named = [r[4:] for r in layer if r.startswith("HTWa")]
    left, rows = {"nodules in the corpus": len(named),
                  "with more than a number in their name": sorted(n for n in named if not re.fullmatch(r"\d{4}", n)),
                  "not under HT Wa on the page": [],
                  "without a seal on the page": [], "without a readable text": []}, []
    for n, t in sorted(text.items()):
        if n not in where:
            left["not under HT Wa on the page"].append(n)
        elif not where[n][1]:
            left["without a seal on the page"].append(n)
        elif not t.replace(LOST, "").strip():
            left["without a readable text"].append(n)
        else:
            rows.append((n, where[n][0], t, where[n][1]))
    return rows, left


def table(rows: list) -> dict:
    """{text: {seal: nodules}}."""
    out = collections.defaultdict(collections.Counter)
    for _, _, t, s in rows:
        out[t][s] += 1
    return dict(out)


def as_few(seals: dict, n: int, few: int, rng: random.Random, draws: int = DRAWS) -> dict | None:
    """n nodules drawn from a sign's: the mean number of different seals, and the share of draws with `few` or fewer."""
    pool = [s for s, c in seals.items() for _ in range(c)]
    if len(pool) < n:
        return None
    got = [len(set(rng.sample(pool, n))) for _ in range(draws)]
    return {"mean seals": st.mean(got), "as few": sum(x <= few for x in got) / draws}


def one_of_each(rows: list) -> list:
    """One nodule for each text of an entry: the entries as the unit."""
    return list({(e, t): (n, e, t, s) for n, e, t, s in reversed(rows)}.values())


def owner(rows: list) -> dict:
    """How many nodules carry another text than the commonest one of their seal, and the seal with the most nodules."""
    per = collections.defaultdict(collections.Counter)
    for _, _, t, s in rows:
        per[s][t] += 1
    size = {s: sum(c.values()) for s, c in per.items()}
    order = sorted(per, key=lambda s: -size[s])
    large = {s: {"nodules": size[s], "texts": len(per[s]), "commonest": list(per[s].most_common(1)[0])}
             for s in order if size[s] >= 10}
    return {"seals": len(per), "nodules": len(rows), "seals with ten nodules or more": large,
            "not the commonest text of their seal": sum(size[s] - max(per[s].values()) for s in per),
            "commonest seal": order[0], "its texts": dict(per[order[0]].most_common())}


def information(pairs: list) -> float:
    """The mutual information of two labels, in bits."""
    n, both = len(pairs), collections.Counter(pairs)
    a, b = collections.Counter(x for x, _ in pairs), collections.Counter(y for _, y in pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in both.items())


def together(rows: list, rng: random.Random, shuffles: int = SHUFFLES) -> dict:
    """Mutual information of text and seal over the entries, against the texts dealt anew."""
    units = one_of_each(rows)
    texts, seals = [t for _, _, t, _ in units], [s for _, _, _, s in units]
    seen, null = information(list(zip(texts, seals))), []
    for _ in range(shuffles):
        rng.shuffle(texts)
        null.append(information(list(zip(texts, seals))))
    return {"entries": len(units), "bits": seen, "dealt anew": st.mean(null), "sd": st.pstdev(null),
            "p": (1 + sum(x >= seen for x in null)) / (1 + shuffles)}


def overlap(a: dict, b: dict) -> float:
    x, y = sum(a.values()), sum(b.values())
    return sum(min(a.get(s, 0) / x, b.get(s, 0) / y) for s in set(a) | set(b))


def measure(rows: list, left: dict, entries: list) -> dict:
    rng = random.Random(SEED)
    units = one_of_each(rows)
    by, by_entry = table(rows), table(units)
    n, n_entry = ({t: sum(c.values()) for t, c in x.items()} for x in (by, by_entry))
    line = 5 * max(len(by[w]) for w in WORDS)
    seals = {s: len(by[s]) for s in SIGNS}
    museum = collections.defaultdict(set)
    for _, m, s, _ in entries:
        if m and s:
            museum[m].add(s)
    merged = {t: len({"13 in CMS" if s in ONE_IN_CMS else s for s in c}) for t, c in by.items()}
    row = lambda t: {"nodules": n[t], "entries": n_entry[t], "seals": len(by[t]), "seals, the five as one": merged[t],
                     "commonest": by[t].most_common(3)}
    more = sum(1 for m in museum if sum(e[1] == m for e in entries) > 1)
    return {
        "nodules with text and seal": len(rows), "entries": len(units), "left out": left,
        "entries with another catalogue number than their seal": odd_entries(entries),
        "museum numbers": {"with a seal": len(museum), "in more than one entry": more,
                           "with more than one": sorted(m for m, s in museum.items() if len(s) > 1)},
        "signs": {s: row(s) for s in SIGNS}, "words": {w: row(w) for w in WORDS},
        "P2": {"line": line, "reaches it": [s for s in SIGNS if seals[s] >= line],
               "targets": {s: seals[s] >= line for s in TARGETS},
               "targets, the five seals as one": {s: merged[s] >= line for s in TARGETS},
               "breaker, a target with one or two seals": any(seals[s] <= 2 for s in TARGETS)},
        "at equal numbers": {w: {s: as_few(by[s], n[w], len(by[w]), rng) for s in SIGNS} for w in WORDS},
        "at equal numbers, in entries": {w: {s: as_few(by_entry[s], n_entry[w], len(by_entry[w]), rng) for s in SIGNS}
                                         for w in WORDS},
        "owner": owner(rows), "owner, in entries": owner(units), "together": together(rows, rng),
        "overlap": {f"{a} {b}": overlap(by[a], by[b]) for i, a in enumerate(SIGNS) for b in SIGNS[i + 1:]},
        "table": {t: dict(by[t].most_common()) for t in sorted(by, key=lambda t: -n[t])}}


def lines(m: dict) -> list:
    left, p2, q, g = m["left out"], m["P2"], m["owner"], m["together"]
    out = ["R749 -- the seals behind the signs on the nodules of Haghia Triada", "",
           f"nodules in the corpus {left['nodules in the corpus']}; with text and seal "
           f"{m['nodules with text and seal']}, in {m['entries']} entries; without a seal on the page "
           f"{len(left['without a seal on the page'])}; without a readable text "
           f"{len(left['without a readable text'])}; not counted "
           f"{', '.join(left['with more than a number in their name'])}; not under HT Wa on the page "
           f"{left['not under HT Wa on the page']}",
           f"museum numbers with a seal {m['museum numbers']['with a seal']}, in more than one entry "
           f"{m['museum numbers']['in more than one entry']}, with more than one seal "
           f"{m['museum numbers']['with more than one']}; entries with another catalogue number than "
           f"their seal {len(m['entries with another catalogue number than their seal'])}", "",
           "text   nodules entries seals  (3, 5, 6, 32 and 122 as one)   the commonest seals"]
    for t, x in {**m["signs"], **m["words"]}.items():
        out.append(f"{t:6s} {x['nodules']:7d} {x['entries']:7d} {x['seals']:5d}  ({x['seals, the five as one']:2d})   "
                   + ", ".join(f"AT {k} {v}" for k, v in x["commonest"]))
    out += ["", f"P2 as written (five times the words' most seals = {p2['line']}): reached by "
            f"{', '.join(p2['reaches it'])}; R567's four "
            f"{'all reach it' if all(p2['targets'].values()) else 'do not all reach it'}, with the five seals as one "
            f"{'as well' if all(p2['targets, the five seals as one'].values()) else 'not all'}; the breaker "
            f"{'fires' if p2['breaker, a target with one or two seals'] else 'does not fire'}", "",
            "at equal numbers: as many drawn from the sign as the word has; mean seals / share of draws with as few"]
    for name, block in (("nodules", m["at equal numbers"]), ("entries", m["at equal numbers, in entries"])):
        for w, x in block.items():
            out.append(f"  {name}, like {w:5s} " + "; ".join(
                f"{s} {v['mean seals']:.1f} / {v['as few']:.3f}" if v else f"{s} too few" for s, v in x.items()))
    out += ["", "if the sign named the owner of the seal, a seal would go with one text: "
            f"{q['not the commonest text of their seal']} of {q['nodules']} nodules have another than its commonest",
            f"AT {q['commonest seal']} has {len(q['its texts'])} texts: "
            + ", ".join(f"{t} {n}" for t, n in q["its texts"].items())]
    for s, x in q["seals with ten nodules or more"].items():
        out.append(f"  AT {s:4s} nodules {x['nodules']:4d}, texts {x['texts']:3d}, commonest {x['commonest'][0]} "
                   f"{x['commonest'][1]}")
    best = sorted(m["overlap"].items(), key=lambda x: -x[1])
    out += ["", f"text and seal together, over {g['entries']} entries: {g['bits']:.2f} bits, dealt anew "
            f"{g['dealt anew']:.2f} (sd {g['sd']:.2f}), p {g['p']:.4f}",
            "overlap of the seals of two signs, the ten largest: " + ", ".join(f"{k} {v:.2f}" for k, v in best[:10]),
            "the same for *301: " + ", ".join(f"{k[5:]} {v:.2f}" for k, v in best if k.startswith("*301"))]
    return out


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    if not os.environ.get("LINA_R736_INPUTS"):
        raise SystemExit("R749 needs J. Younger's page: set LINA_R736_INPUTS to the folder that holds " + str(PAGE))
    raw = (Path(os.environ["LINA_R736_INPUTS"]) / PAGE).read_bytes()
    if hashlib.sha256(raw).hexdigest() != PAGE_SHA256:
        raise SystemExit("Younger's page is not the pinned capture")
    layer = CURRENT.read_bytes()
    entries = read_page(raw)
    m = measure(*join(entries, json.loads(layer)), entries)
    out = {"round": 749, "corpus_sha256": hashlib.sha256(layer).hexdigest(), "page_sha256": PAGE_SHA256, "seed": SEED,
           **m}
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(lines(m)) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines(m)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
