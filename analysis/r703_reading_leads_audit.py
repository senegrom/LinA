"""
R703 -- WHAT A FULL READING ADDS: POST-HOC LEADS FROM READING ALL 1,721 RECORDS, CHECKED MECHANICALLY
===================================================================================================

On 2026-09-22 every record of the corpus was read once, in order, as a one-line
transcript (site, support, scribe, findspot, then the text line by line). This
round (a) regenerates that transcript so the reading can be repeated
(reports/r703/corpus_reading_transcript.txt), (b) profiles what the corpus is
when read end to end, and (c) re-derives every observation the reading produced
from the corpus file, attaches a chance calibration where one is possible, and
records which earlier round already covers what.

Nothing here is a finding. The observations were selected by eye after seeing
the data, so every probability below is post hoc; each is shown next to a
declared multiplicity factor for the choices the eye could have made, and the
status labels are:
  POST_HOC_LEAD  the calibration survives the declared multiplicity correction
                 (corrected p < 0.05) -- worth a registered test on new data;
  WEAK_LEAD      it does not;
  OBSERVATION    no calibration is possible (a fact worth recording);
  KNOWN          an earlier round covers it (pointer given; not re-claimed).

Leads:
  L1 roster complementarity: QA-RA2-WA (HT 86) and QE-RA2-U (HT 95) fill the one
     non-shared place of an otherwise identical six-recipient grain roster.
  L2 an architecture word family -SI-(A-)TE (Knossos and Malia wall inscriptions).
  L3 -NA-SI words in ledger headings, and the formula's U-NA-KA-NA-SI.
  L4 the PKZa11 / PKZa12 two-witness formula text (Palaikastro), aligned.
  L5 scribe-bound spellings (KI-RE-TA-NA / KI-RE-TA2 / KI-RI-TA2).
  L6 one-sign insertion pairs inside one document (ZA 10: TA-NA-TE / A-TA-NA-TE,
     A-KU-MI-NA / A-DU-KU-MI-NA), tested corpus-wide against a document
     permutation, with one-sign substitution pairs (R698's object) as contrast.
  L7 how often the corpus repeats itself: a census of parallel lists.

Claim ceiling. Leads and facts only: no reading, gloss, sign value, identity
of persons or places, or affiliation. Nothing here enters FINDINGS.md as a
result; L1-L3 and L6 are registered as leads for tests on new data or on
collation. Standard library only; deterministic.
"""
from __future__ import annotations

import collections
import importlib.util
import itertools
import json
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


r692 = _load("r692", "analysis/r692_language_typology_probes.py")
r654d = _load("r654_consensus_translation_data", "analysis/r654_consensus_translation_data.py")

CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_DIR = ROOT / "reports" / "r703"
OUT_JSON = OUT_DIR / "reading_leads.json"
OUT_TRANSCRIPT = OUT_DIR / "corpus_reading_transcript.txt"
OUT_RESULTS = ROOT / "analysis" / "r703_reading_leads_audit_results.txt"
SEED = 70320260922
N_PERM = 10000
DIVIDER = "\U00010101"
LACUNA = "\U0001076B"
SIGN_RE = re.compile(r"[A-Z]+[AEIOU][₂₃]?|[AEIOU][₂₃]?|\*\d+[A-Z]?")
PLAIN_RE = re.compile(r"([A-Z]*)([AEIOU])[₂₃]?")
FRACTION_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉")

KNOWN = [
    ("the Zakros 'Stone vessel' support mistag", "R529 / R534 / R617 / R654 (its re-entry into R692-R696 is R702)"),
    ("reduplication (SA-SA, DI-DI, TI-TI, KI-KI, QA-QA ...)", "R528, R692 Q4 (exact repeats at chance)"),
    ("A- / I- / JA- prefixes; -JA / -TE / -TI / -NA / -SE endings", "R627 (no affix passes held-out productivity; A- p = 0.073), R377 (-SE weak)"),
    ("long words that concatenate attested words (JA-SA-U-NA-KA-NA-SI ...)", "R344 compound parsing"),
    ("architecture words ending in -TE; the Samothrace nodule JA-SA SA-RA TE", "open_exploration (uncalibrated; L2 sharpens the first)"),
    ("the same label on objects from different sites (*306-TA-JE, NU-RO, I-DA ...)", "R628 cross-site isolated labels"),
    ("variants written by one scribe / in one document", "R698 (substitution alternants never share a document; INDETERMINATE)"),
    ("the Zakros ledger archive and its -ZA-SE names", "R534"),
    ("regional variation of the libation formula", "R502"),
    ("personnel-with-grain rows (PE 1: 72 persons / 36 grain)", "R454 named-ration genre"),
    ("a/b sides of HT 9, HT 86, HT 95 are one document each", "R515"),
]

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line)


# ----------------------------------------------------------------------------
# tokens and metadata
# ----------------------------------------------------------------------------

def is_word(t: str) -> bool:
    return "-" in t and all(s and SIGN_RE.fullmatch(s) for s in t.split("-"))


def is_numeral(t: str) -> bool:
    return bool(t) and all(c.isdigit() or c in FRACTION_CHARS for c in t)


def signs(t: str) -> list[str]:
    return t.split("-")


def consonant(sign: str):
    m = PLAIN_RE.fullmatch(sign)
    return m.group(1) if m else None


def corrected_support(key: str, raw: str) -> str:
    return r654d.METADATA_CHANGES.get(key, (None, raw))[1]


def base_id(key: str) -> str:
    """Sides a/b of one tablet are one document (R515)."""
    m = re.fullmatch(r"(.*\d)([a-z])", key)
    return m.group(1) if m else key


def natkey(k: str):
    m = re.match(r"([A-Za-z]+)(\d*)(.*)", k)
    return (m.group(1), int(m.group(2)) if m.group(2) else 0, m.group(3))


def write_transcript(d: dict) -> int:
    by_site = collections.defaultdict(list)
    for k, r in d.items():
        by_site[r.get("site", "")].append(k)
    lines = ["# Linear A corpus reading transcript (R703): one line per record, text lines joined by ' / ',",
             "# word dividers as '|', lacunae as '[?]'. Source: data/lineara.xyz/inscriptions.json; support shown",
             "# as corrected by the adopted R654 overlay (raw value in braces when it differs)."]
    for site in sorted(by_site, key=lambda s: (-len(by_site[s]), s)):
        lines.append(f"######## SITE: {site or '(unassigned)'} ({len(by_site[site])})")
        for k in sorted(by_site[site], key=natkey):
            r = d[k]
            cur, parts = [], []
            for t in r.get("transliteratedWords") or []:
                if t == "\n":
                    parts.append(cur)
                    cur = []
                elif t == DIVIDER:
                    cur.append("|")
                else:
                    cur.append(t.replace(LACUNA, "[?]"))
            parts.append(cur)
            body = " / ".join(" ".join(x) for x in parts if x)
            sup = corrected_support(k, r.get("support", ""))
            if sup != r.get("support", ""):
                sup = f"{sup} {{raw: {r.get('support', '')}}}"
            meta = ",".join(x for x in [sup, r.get("context", ""), r.get("scribe", ""), r.get("findspot", "")] if x)
            lines.append(f"{k} [{meta}] :: {body}")
    OUT_TRANSCRIPT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return len(lines)


# ----------------------------------------------------------------------------
# profile
# ----------------------------------------------------------------------------

def profile(d: dict) -> dict:
    kinds = collections.Counter()
    tok = collections.Counter()
    by_support = collections.Counter()
    one_token_nodules = 0
    for k, r in d.items():
        tw = r.get("transliteratedWords") or []
        content = [t for t in tw if t not in ("\n", DIVIDER)]
        words = [t for t in tw if is_word(t)]
        if not content:
            kinds["empty"] += 1
        elif not words:
            kinds["no_multi_sign_word"] += 1
        elif len(words) == 1:
            kinds["one_multi_sign_word"] += 1
        else:
            kinds["two_or_more_multi_sign_words"] += 1
        sup = corrected_support(k, r.get("support", ""))
        if sup == "Nodule" and len(content) == 1 and not is_word(content[0]):
            one_token_nodules += 1
        for t in words:
            tok[t] += 1
            by_support[sup] += 1
    return {"records": len(d), "content_classes": dict(kinds), "one_token_nodules": one_token_nodules,
            "multi_sign_word_tokens": sum(tok.values()), "multi_sign_word_types": len(tok),
            "hapax_types": sum(1 for c in tok.values() if c == 1),
            "tokens_by_corrected_support": dict(by_support.most_common())}


# ----------------------------------------------------------------------------
# helpers on the R692 layout (entries = words followed by a numeral or logogram+numeral)
# ----------------------------------------------------------------------------

def admin_documents(records: list[dict]) -> dict[str, list[str]]:
    docs = collections.defaultdict(list)
    for rec in records:
        if corrected_support(rec["id"], rec["support"]) == "Tablet":
            docs[base_id(rec["id"])].extend(rec["entries"])
    return docs


def quantity_after(d: dict, key: str, word: str):
    tw = [t for t in d[key]["transliteratedWords"] if t != DIVIDER]
    out = []
    for i, t in enumerate(tw):
        if t == word:
            nxt = tw[i + 1:i + 3]
            if nxt and is_numeral(nxt[0]):
                out.append(nxt[0])
            elif len(nxt) == 2 and is_numeral(nxt[1]):
                out.append(nxt[1])
    return out


def binom_tail(k: int, n: int, p: float) -> float:
    return sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k, n + 1))


def status(p_corrected: float) -> str:
    return "POST_HOC_LEAD" if p_corrected < 0.05 else "WEAK_LEAD"


# ----------------------------------------------------------------------------
# L1 roster complementarity
# ----------------------------------------------------------------------------

def lead_roster(d, records, types_by_doc_support):
    docs = admin_documents(records)
    a, b = docs["HT86"], docs["HT95"]
    sa, sb = set(a), set(b)
    shared = sorted(sa & sb)
    only_a, only_b = sorted(sa - sb), sorted(sb - sa)
    quantities = {side: {t: quantity_after(d, side, t) for t in dict.fromkeys(words) if t in d[side]["transliteratedWords"]}
                  for side, words in (("HT86a", a), ("HT95a", b), ("HT95b", b))}
    # base rate: pairs of 3-sign word types on HT tablets sharing the middle sign and the first-sign
    # consonant row with a different first sign (the QE-RA2-U / QA-RA2-WA relation)
    ht3 = sorted(t for t, sups in types_by_doc_support.items() if "HT_TABLET" in sups and len(signs(t)) == 3)

    def related(x, y):
        X, Y = signs(x), signs(y)
        cx, cy = consonant(X[0]), consonant(Y[0])
        return X[1] == Y[1] and X[0] != Y[0] and cx is not None and cx == cy

    pairs = list(itertools.combinations(ht3, 2))
    hits = [(x, y) for x, y in pairs if related(x, y)]
    base = len(hits) / len(pairs)
    factor = 10  # declared: alternative similarity definitions the eye could have used
    return {"documents": {"HT86": a, "HT95": b}, "shared": shared, "only_HT86": only_a, "only_HT95": only_b,
            "quantities": quantities, "ht_three_sign_types": len(ht3), "pairs": len(pairs), "related_pairs": len(hits),
            "related_examples": hits[:30], "base_rate": base, "multiplicity_factor": factor,
            "p_corrected": min(1.0, base * factor), "status": status(min(1.0, base * factor)),
            "falsifier": "HT 95b line 2 is damaged ([?] | [?]); a collation reading QA-RA2-WA there refutes the identity",
            "alternative": "a different recipient replaced QE-RA2-U in HT 86 (not excluded by the data)"}


# ----------------------------------------------------------------------------
# L2 architecture -SI-(A-)TE
# ----------------------------------------------------------------------------

def lead_architecture(d, type_records):
    arch = sorted(k for k, r in d.items() if r.get("support") == "Architecture")
    arch_words = {k: [t for t in d[k]["transliteratedWords"] if is_word(t)] for k in arch}
    pat = re.compile(r"(^|-)SI-(A-)?TE$")
    hits = sorted(k for k, ws in arch_words.items() if any(pat.search(t) for t in ws))
    all_types = sorted(type_records)
    others = [t for t in all_types if not (type_records[t] <= set(arch))]
    other_matches = sorted(t for t in others if pat.search(t))
    base = len(other_matches) / len(others)
    p_raw = binom_tail(len(hits), len(arch), base)
    supports = {r.get("support", "") for r in d.values()}
    end2 = {"-".join(signs(t)[-2:]) for t in all_types if len(signs(t)) >= 2}
    end3 = {"-".join(signs(t)[-3:]) for t in all_types if len(signs(t)) >= 3}
    factor = len(supports) * (len(end2) + len(end3))
    return {"architecture_records": arch_words, "matching_records": hits,
            "other_types_with_ending": {t: sorted(type_records[t]) for t in other_matches},
            "base_rate": base, "p_raw": p_raw, "multiplicity_factor": factor,
            "p_corrected": min(1.0, p_raw * factor), "status": status(min(1.0, p_raw * factor)),
            "note": "KE-SI-TE / QE-SI-TE is in R687's minimal pairs (K/Q, same vowel); KA-A-SI-TE (Thera jar, 120 units) transposes KA-SI-A-TE"}


# ----------------------------------------------------------------------------
# L3 -NA-SI in headings
# ----------------------------------------------------------------------------

def lead_nasi(d, type_records):
    tot = head = 0
    nasi = []
    endings = set()
    for k, r in d.items():
        if corrected_support(k, r.get("support", "")) != "Tablet":
            continue
        tw = r.get("transliteratedWords") or []
        first_line_len = tw.index("\n") if "\n" in tw else len(tw)
        for i, t in enumerate(tw):
            if not is_word(t):
                continue
            nxt = [x for x in tw[i + 1:i + 4] if x != DIVIDER]
            entry = bool(nxt) and (is_numeral(nxt[0]) or (len(nxt) > 1 and not is_word(nxt[0]) and nxt[0] != "\n" and is_numeral(nxt[1])))
            is_head = i < first_line_len and not entry
            tot += 1
            head += is_head
            endings.add("-".join(signs(t)[-2:]))
            if re.search(r"-NA-SI$", t):
                nasi.append({"record": k, "word": t, "heading": is_head})
    k_head = sum(1 for x in nasi if x["heading"])
    base = head / tot
    p_raw = binom_tail(k_head, len(nasi), base)
    factor = len(endings)
    family = {t: sorted(type_records[t]) for t in sorted(type_records) if re.search(r"-NA-SI(-|$)", t)}
    return {"admin_word_tokens": tot, "heading_tokens": head, "base_rate": base, "nasi_tokens": nasi,
            "nasi_in_heading": k_head, "p_raw": p_raw, "multiplicity_factor": factor,
            "p_corrected": min(1.0, p_raw * factor), "status": status(min(1.0, p_raw * factor)),
            "family_all_registers": family}


# ----------------------------------------------------------------------------
# L4 PKZa11 / PKZa12
# ----------------------------------------------------------------------------

PK_ALIGNMENT = [  # (PKZa11, PKZa12, confidence) -- declared by the reader, checked below
    ("A-TA-I-*301-WA-E", "A-TA-I-*301-WA-JA", "secure: first word of both"),
    ("A-DI-KI-TE-TE", "A-DI-KI-TE", "secure: second word of both"),
    ("SA-SA-RA-ME", "RA-ME", "uncertain: PKZa11 writes A / SA-SA-RA-ME across a line; PKZa12 line 3 is damaged"),
    ("A-KO-A-NE", "A-NE", "uncertain: order differs (before vs after the -RA-ME word)"),
    ("U-NA-RU-KA-NA-TI", "U-NA-RU-KA-JA-SI", "secure: the U-NA-(RU-)KA- word of both"),
    ("I-NA-JA-PA-QA", "JA-PA-QA", "secure: last word of both (PKZa12 writes JA JA-PA-QA)"),
]


def edit_location(a: str, b: str) -> dict:
    A, B = signs(a), signs(b)
    pre = 0
    while pre < min(len(A), len(B)) and A[pre] == B[pre]:
        pre += 1
    suf = 0
    while suf < min(len(A), len(B)) - pre and A[-1 - suf] == B[-1 - suf]:
        suf += 1
    diff_a, diff_b = A[pre:len(A) - suf], B[pre:len(B) - suf]
    if pre > 0 and suf == 0:
        where = "right edge"
    elif pre == 0 and suf > 0:
        where = "left edge"
    elif pre > 0 and suf > 0:
        where = "interior"
    else:
        where = "whole word"
    return {"common_prefix": pre, "common_suffix": suf, "differs": ["-".join(diff_a), "-".join(diff_b)], "where": where}


def lead_pk(d):
    w11 = [t for t in d["PKZa11"]["transliteratedWords"] if is_word(t)]
    w12 = [t for t in d["PKZa12"]["transliteratedWords"] if is_word(t)]
    rows = []
    for a, b, conf in PK_ALIGNMENT:
        if a not in w11 or b not in w12:
            raise AssertionError(f"PK alignment word missing: {a} / {b}")
        rows.append({"PKZa11": a, "PKZa12": b, "confidence": conf, **edit_location(a, b)})
    return {"PKZa11_words": w11, "PKZa12_words": w12, "aligned": rows, "status": "OBSERVATION"}


# ----------------------------------------------------------------------------
# L5 scribe-bound spellings
# ----------------------------------------------------------------------------

def lead_scribes(d):
    fams = [["KI-RE-TA-NA", "KI-RE-TA₂", "KI-RI-TA₂"], ["QE-RA₂-U", "QA-RA₂-WA", "QE-RA₂-JA"]]
    out = []
    for fam in fams:
        rows = []
        for t in fam:
            recs = sorted((k for k, r in d.items() if t in (r.get("transliteratedWords") or [])), key=natkey)
            rows.append({"word": t, "records": recs, "scribes": sorted({d[k]["scribe"] for k in recs if d[k].get("scribe")})})
        out.append(rows)
    return {"families": out, "status": "OBSERVATION", "covered_in_general_by": "R698 (INDETERMINATE)"}


# ----------------------------------------------------------------------------
# L6 within-document one-sign insertion vs substitution pairs
# ----------------------------------------------------------------------------

def indel1(x: list[str], y: list[str]) -> bool:
    if len(x) == len(y):
        return False
    if len(x) > len(y):
        x, y = y, x
    if len(y) - len(x) != 1:
        return False
    return any(y[:i] + y[i + 1:] == x for i in range(len(y)))


def sub1(x: list[str], y: list[str]) -> bool:
    return len(x) == len(y) and sum(1 for a, b in zip(x, y) if a != b) == 1


def relation(types: list[str], fn) -> dict[str, set]:
    adj = collections.defaultdict(set)
    for a, b in itertools.combinations(types, 2):
        if fn(signs(a), signs(b)):
            adj[a].add(b)
            adj[b].add(a)
    return adj


def count_within(doc_sets: list[set], adj: dict) -> int:
    return sum(len(adj[u] & s) for s in doc_sets for u in s if u in adj) // 2


def list_within(doc_sets: list[set], adj: dict) -> list[tuple[str, str]]:
    return sorted({tuple(sorted((u, v))) for s in doc_sets for u in s for v in adj.get(u, ()) if v in s})


def lead_indel(records, rng):
    docs = admin_documents(records)
    doc_ids = sorted(docs, key=natkey)
    toks = [[t for t in docs[k] if len(signs(t)) >= 2] for k in doc_ids]
    obs_sets = [set(t) for t in toks]
    types = sorted({t for ts in toks for t in ts})
    adj_i, adj_s = relation(types, indel1), relation(types, sub1)
    obs_indel = list_within(obs_sets, adj_i)
    obs_sub = list_within(obs_sets, adj_s)
    # null: permute entry-word tokens across documents, each document keeping its token count
    pool = [t for ts in toks for t in ts]
    sizes = [len(ts) for ts in toks]
    ge_i = ge_s = 0
    sum_i = sum_s = 0.0
    for _ in range(N_PERM):
        rng.shuffle(pool)
        sets, pos = [], 0
        for n in sizes:
            sets.append(set(pool[pos:pos + n]))
            pos += n
        ni = count_within(sets, adj_i)
        ns = count_within(sets, adj_s)
        ge_i += ni >= len(obs_indel)
        ge_s += ns >= len(obs_sub)
        sum_i += ni
        sum_s += ns
    p_i = (ge_i + 1) / (N_PERM + 1)
    p_s = (ge_s + 1) / (N_PERM + 1)
    per_doc = {k: n for k, s in zip(doc_ids, obs_sets) if (n := count_within([s], adj_i))}
    return {"documents": len(doc_ids), "entry_tokens": len(pool), "entry_types": len(types),
            "indel_pairs_in_lexicon": sum(len(v) for v in adj_i.values()) // 2,
            "substitution_pairs_in_lexicon": sum(len(v) for v in adj_s.values()) // 2,
            "indel_pairs_within_documents": obs_indel, "indel_observed": len(obs_indel), "indel_null_mean": sum_i / N_PERM,
            "indel_p": p_i, "substitution_pairs_within_documents": obs_sub, "substitution_observed": len(obs_sub),
            "substitution_null_mean": sum_s / N_PERM, "substitution_p": p_s,
            "documents_with_indel_pairs": per_doc,
            "status": "POST_HOC_LEAD" if p_i < 0.01 else "WEAK_LEAD",
            "note": "prompted by ZA 10 (post hoc); the statistic is corpus-wide; no Linear B document control exists in-repo"}


# ----------------------------------------------------------------------------
# L7 parallel-list census
# ----------------------------------------------------------------------------

def lead_parallels(records):
    sides = collections.defaultdict(list)
    for rec in records:
        if corrected_support(rec["id"], rec["support"]) == "Tablet" and len(rec["entries"]) >= 3:
            sides[rec["id"]] = rec["entries"]
    cross, within = [], []
    for x, y in itertools.combinations(sorted(sides, key=natkey), 2):
        shared = set(sides[x]) & set(sides[y])
        if len(shared) >= 3:
            row = {"a": x, "b": y, "shared": len(shared), "only_a": sorted(set(sides[x]) - set(sides[y])),
                   "only_b": sorted(set(sides[y]) - set(sides[x]))}
            (within if base_id(x) == base_id(y) else cross).append(row)
    complementary = []
    for row in cross + within:
        if len(row["only_a"]) == 1 and len(row["only_b"]) == 1:
            complementary.append((row["a"], row["b"], row["only_a"][0], row["only_b"][0]))
    return {"cross_document_pairs": cross, "same_tablet_side_pairs": within,
            "complementary_single_slots": complementary, "status": "OBSERVATION"}


# ----------------------------------------------------------------------------
# main
# ----------------------------------------------------------------------------

def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    d = json.loads(CORPUS.read_text(encoding="utf-8"))
    records = r692.load_la_layout()
    type_records = collections.defaultdict(set)
    types_by_doc_support = collections.defaultdict(set)
    for k, r in d.items():
        for t in r.get("transliteratedWords") or []:
            if is_word(t):
                type_records[t].add(k)
                if k.startswith("HT") and corrected_support(k, r.get("support", "")) == "Tablet":
                    types_by_doc_support[t].add("HT_TABLET")
    w("=" * 78)
    w("R703 -- WHAT A FULL READING ADDS: POST-HOC LEADS FROM READING ALL 1,721 RECORDS")
    w("=" * 78)
    w()
    w("CLAIM CEILING: leads and facts only; every probability is post hoc and shown with a declared")
    w("multiplicity factor; no reading, gloss, value, identity or affiliation. Not for FINDINGS.md as a result.")
    w(f"Seed={SEED}; document permutations={N_PERM}; stdlib only.")
    w()
    n_lines = write_transcript(d)
    prof = profile(d)
    w(f"TRANSCRIPT: {OUT_TRANSCRIPT.relative_to(ROOT).as_posix()} ({n_lines} lines)")
    w()
    w("WHAT THE CORPUS IS, READ END TO END")
    c = prof["content_classes"]
    w(f"  {prof['records']} records: {c.get('no_multi_sign_word', 0)} carry no word of two or more signs (single signs,")
    w(f"  logograms, numerals; {prof['one_token_nodules']} are one-token nodules), {c.get('one_multi_sign_word', 0)} carry one word, "
      f"{c.get('two_or_more_multi_sign_words', 0)} carry two or more, {c.get('empty', 0)} are empty.")
    w(f"  {prof['multi_sign_word_tokens']} word tokens of two or more signs; {prof['multi_sign_word_types']} types, "
      f"{prof['hapax_types']} of them attested once ({prof['hapax_types'] / prof['multi_sign_word_types']:.0%}).")
    w("  word tokens by (corrected) support: " + ", ".join(f"{k} {v}" for k, v in prof["tokens_by_corrected_support"].items()))
    w()

    l1 = lead_roster(d, records, types_by_doc_support)
    w(f"L1  ROSTER COMPLEMENTARITY (HT 86 vs HT 95, sides merged) -- {l1['status']}")
    w(f"    shared recipients ({len(l1['shared'])}): {', '.join(l1['shared'])}")
    w(f"    only in HT 86: {', '.join(l1['only_HT86'])}; only in HT 95: {', '.join(l1['only_HT95'])}")
    for doc, q in l1["quantities"].items():
        w(f"    {doc}: " + "; ".join(f"{t} {'/'.join(v) if v else '-'}" for t, v in q.items()))
    w(f"    base rate of the relation (same middle sign, same first-sign consonant row, different first sign) among")
    w(f"    {l1['pairs']} pairs of {l1['ht_three_sign_types']} three-sign HT tablet types: {l1['related_pairs']} = {l1['base_rate']:.4f};")
    w(f"    x declared factor {l1['multiplicity_factor']} = {l1['p_corrected']:.3f}")
    w(f"    falsifier: {l1['falsifier']}")
    w(f"    alternative: {l1['alternative']}")
    w()

    l2 = lead_architecture(d, type_records)
    w(f"L2  ARCHITECTURE WORD FAMILY -SI-(A-)TE -- {l2['status']}")
    w("    architecture records: " + "; ".join(f"{k} {' '.join(v)}" for k, v in l2["architecture_records"].items()))
    w(f"    matching: {', '.join(l2['matching_records'])} ({len(l2['matching_records'])} of {len(l2['architecture_records'])})")
    w("    the ending elsewhere: " + "; ".join(f"{t} {','.join(v)}" for t, v in l2["other_types_with_ending"].items()))
    w(f"    base rate {l2['base_rate']:.4f}; P(>= {len(l2['matching_records'])} of {len(l2['architecture_records'])}) = {l2['p_raw']:.2e}; "
      f"x factor {l2['multiplicity_factor']} (support classes x distinct 2- and 3-sign endings) = {l2['p_corrected']:.3g}")
    w(f"    {l2['note']}")
    w()

    l3 = lead_nasi(d, type_records)
    w(f"L3  -NA-SI WORDS IN LEDGER HEADINGS -- {l3['status']}")
    w("    admin -NA-SI tokens: " + "; ".join(f"{x['record']} {x['word']}{' (heading)' if x['heading'] else ''}" for x in l3["nasi_tokens"]))
    w(f"    heading share of all admin word tokens {l3['heading_tokens']}/{l3['admin_word_tokens']} = {l3['base_rate']:.3f}; "
      f"-NA-SI {l3['nasi_in_heading']}/{len(l3['nasi_tokens'])}; P = {l3['p_raw']:.4f}; x factor {l3['multiplicity_factor']} "
      f"(distinct 2-sign endings) = {l3['p_corrected']:.3g}")
    w("    the -NA-SI family in all registers: " + "; ".join(f"{t} {','.join(v)}" for t, v in l3["family_all_registers"].items()))
    w()

    l4 = lead_pk(d)
    w("L4  PKZa11 / PKZa12, ONE FORMULA IN TWO WITNESSES (Palaikastro) -- OBSERVATION")
    for row in l4["aligned"]:
        w(f"    {row['PKZa11']:<18} ~ {row['PKZa12']:<18} {row['where']:<11} differs {row['differs'][0] or '0'} / {row['differs'][1] or '0'}  [{row['confidence']}]")
    w()

    l5 = lead_scribes(d)
    w("L5  SCRIBE-BOUND SPELLINGS -- OBSERVATION (R698 covers the general question)")
    for fam in l5["families"]:
        w("    " + "; ".join(f"{r['word']} {','.join(r['records'])} [{', '.join(r['scribes']) or 'no scribe'}]" for r in fam))
    w()

    l6 = lead_indel(records, random.Random(SEED))
    w(f"L6  ONE-SIGN INSERTION PAIRS INSIDE ONE DOCUMENT -- {l6['status']} (post hoc; prompted by ZA 10)")
    w(f"    {l6['documents']} ledger documents (sides merged), {l6['entry_tokens']} entry tokens of >= 2 signs")
    w(f"    insertion pairs within a document: {l6['indel_observed']} (null {l6['indel_null_mean']:.2f}; p = {l6['indel_p']:.4f}): "
      + "; ".join(f"{a} / {b}" for a, b in l6["indel_pairs_within_documents"]))
    w(f"    substitution pairs within a document: {l6['substitution_observed']} (null {l6['substitution_null_mean']:.2f}; "
      f"p = {l6['substitution_p']:.4f})" + (": " + "; ".join(f"{a} / {b}" for a, b in l6["substitution_pairs_within_documents"]) if l6["substitution_pairs_within_documents"] else ""))
    w()

    l7 = lead_parallels(records)
    w("L7  HOW OFTEN THE CORPUS REPEATS ITSELF -- OBSERVATION")
    w("    cross-document list pairs sharing >= 3 entry words: "
      + "; ".join(f"{r['a']}~{r['b']} ({r['shared']})" for r in l7["cross_document_pairs"]))
    w("    same-tablet side pairs: " + "; ".join(f"{r['a']}~{r['b']} ({r['shared']})" for r in l7["same_tablet_side_pairs"]))
    w("    single complementary slots: " + "; ".join(f"{a}~{b}: {x} / {y}" for a, b, x, y in l7["complementary_single_slots"]))
    w()

    w("KNOWN (checked against earlier rounds; not re-claimed)")
    for what, where in KNOWN:
        w(f"  - {what}: {where}")
    w()
    leads = {"L1": l1["status"], "L2": l2["status"], "L3": l3["status"], "L4": "OBSERVATION", "L5": "OBSERVATION",
             "L6": l6["status"], "L7": "OBSERVATION"}
    w("STATUS")
    for k, v in leads.items():
        w(f"  {k}: {v}")
    w("  No lead is a finding. POST_HOC_LEADs are registered for tests on new texts or on collation.")
    w()
    hashes = {"corpus": r692.r687.sha256(CORPUS), "transcript": r692.r687.sha256(OUT_TRANSCRIPT),
              "overlay_module": r692.r687.sha256(ROOT / "analysis" / "r654_consensus_translation_data.py")}
    w("INPUT / OUTPUT HASHES")
    for k, v in hashes.items():
        w(f"  {k}: {v}")
    w()
    w("Outputs:")
    for p in (OUT_JSON, OUT_TRANSCRIPT):
        w(f"  {p.relative_to(ROOT).as_posix()}")
    result = {"round": "r703", "seed": SEED, "permutations": N_PERM, "profile": prof,
              "L1_roster": l1, "L2_architecture": l2, "L3_nasi_headings": l3, "L4_pk_two_witness": l4,
              "L5_scribe_spellings": l5, "L6_within_document_pairs": l6, "L7_parallel_census": l7,
              "known": [{"observation": a, "covered_by": b} for a, b in KNOWN], "status": leads, "hashes": hashes}
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
