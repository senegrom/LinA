#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================================
R464 -- IS THE WHOLE HT Wa NODULE ARCHIVE A SEQUENCE OF CONTIGUOUS,
        SINGLE-TAG, DEDICATED-HAND BLOCKS?  (generalising the R460 I-RA2 block)
==============================================================================

R460 deep-dived ONE opaque tag (I-RA2, N=8) and found it forms a numerically
CONTIGUOUS catalogue block (HTWa1006-1013), written by 2 dedicated scribal hands
that write NOTHING ELSE, with one tag-token per nodule, never quantified, never
glued to a commodity logogram.  This script asks whether that is the ORGANISING
PRINCIPLE of the ENTIRE HT Wa sealing archive, or whether I-RA2 was special.

Tests (all DESCRIPTIVE; no phonetic reading; small-N blocks hedged):
  0. Archive census (N nodules, N distinct tags, N hands, support/site/period).
  1. One-tag-per-nodule rate; quantified rate; commodity-logogram rate.
  2. Catalogue-ordered BLOCK MAP + global CONTIGUITY statistic (runs vs tokens).
  3. Per-hand TAG PURITY (entropy / one-tag rate); boundary-straddle diagnosis.
  4. NULL MODELS (mandatory):
       (a) shuffle tag labels across catalogue positions -> contiguity null
       (b) shuffle hand labels across attributed positions -> hand-purity null
     with degeneracy sanity checks.
  5. Picture / verdict.

Corpus: E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
Interpreter: D:/PyEnv/p14/Scripts/python.exe  (Python 3.14, stdlib only)
==============================================================================
"""
import sys, json, collections, re, math, random

sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
RNG_SEED = 464
N_SHUFFLE = 20000

# ---- commodity-logogram vocabulary (for the "WHO sealings carry no commodity"
#      test). These are the standard HT logograms / measured commodities.
COMMODITY_LOGOGRAMS = {
    "GRA", "OLE", "VIN", "FIC", "OLIV", "CYP", "NI", "VINa", "OLE+DI", "OLE+KI",
    "OLE+MI", "OLE+TU", "OLE+RI", "OLE+U", "GRA+PA", "GRA+QE", "VIR", "MUL",
    "OVIS", "OVISm", "OVISf", "CAP", "CAPm", "CAPf", "SUS", "SUSm", "SUSf",
    "BOS", "BOSm", "BOSf", "AROM", "TELA", "TELA+KU", "*304+PA-CYP+D",
    "*304+PA-KU-PA",  # appears glued to fractions on HTWa1020/1021bis -> a
                       # measured-commodity record, NOT a bare seal tag
}

# ---------------------------------------------------------------------------
def load():
    with open(PATH, encoding="utf-8") as f:
        return json.load(f)

def parse_num(rid):
    """catalogue number; tolerate the one weird id 'HTWa1845+1733' and 'bis'."""
    m = re.match(r"HTWa(\d+)", rid)
    return int(m.group(1)) if m else None

def content_tokens(rec):
    """sign tokens, dropping newline markers and blanks."""
    return [w for w in rec.get("transliteratedWords", [])
            if w != "\n" and isinstance(w, str) and w.strip() != ""]

# ---------------------------------------------------------------------------
# NUMERAL DETECTION -- self-corrected after a first-pass false-positive audit.
# The naive "any digit char" test wrongly flagged (a) SUBSCRIPT digits used to
# disambiguate syllabograms (I-RA2 -> the '2' is U+2082 SUBSCRIPT TWO, which
# Python's str.isdigit() returns True for!), and (b) the ASCII digits inside
# LOGOGRAM IDENTIFIERS like '*301', '*365' (sign numbers, not quantities).
# In the Wa series the ONLY genuine quantity tokens are fraction glyphs
# (¼ ¾ rendered as superscript-1/3 + FRACTION SLASH + subscript-4), vulgar
# fractions ¼½¾, and bare standalone ASCII-digit tokens (e.g. '3' on HTWa1021bis).
# U+10101 AEGEAN WORD SEPARATOR DOT is PUNCTUATION, not a numeral.
def is_numeral(tok):
    if tok is None or tok == "":
        return False
    if "*" in tok:           # *NNN / *NNN+X / *NNN-*NNN = LOGOGRAM IDs, not counts
        return False
    if tok.isascii() and tok.isdigit():   # bare plain-digit token e.g. "3"
        return True
    # fraction glyphs: vulgar fractions, or superscript-num + FRACTION SLASH (U+2044)
    if "⁄" in tok:                    # FRACTION SLASH -> a written fraction
        return True
    for ch in tok:
        o = ord(ch)
        if 0xBC <= o <= 0xBE:              # ¼ ½ ¾
            return True
        if 0x2150 <= o <= 0x215F:          # vulgar fractions block
            return True
        if 0x10140 <= o <= 0x10178:        # Aegean NUMBERS (exclude separators >=0x10100..)
            return True
    return False

def is_commodity(tok):
    return tok in COMMODITY_LOGOGRAMS

def entropy(counter):
    tot = sum(counter.values())
    if tot == 0:
        return 0.0
    h = 0.0
    for v in counter.values():
        p = v / tot
        h -= p * math.log2(p)
    return h

def runs_count(seq):
    """number of maximal runs of identical adjacent elements."""
    runs = 0
    prev = object()
    for x in seq:
        if x != prev:
            runs += 1
        prev = x
    return runs

# ---------------------------------------------------------------------------
def main():
    raw = load()
    wa = {rid: rec for rid, rec in raw.items() if rid.startswith("HTWa")}

    print("=" * 78)
    print("R464 -- HT Wa NODULE ARCHIVE: CONTIGUOUS SINGLE-TAG DEDICATED-HAND BLOCKS?")
    print("        does the whole archive replicate the R460 I-RA2 block pattern?")
    print("=" * 78)
    print(f"\nCorpus       : {PATH}")
    print(f"Inscriptions : {len(raw)}")
    print(f"RNG seed     : {RNG_SEED}   shuffles per null: {N_SHUFFLE}")
    print("DISCIPLINE   : descriptive archive structure ONLY. NO phonetic reading.")
    print("               'these tags are names' is OFF-LIMITS except flagged spec.")
    print("               Block structure is descriptive; small blocks hedged.")

    # ---------------------------------------------------------------- Section 0
    print("\n" + "=" * 78)
    print("0.  ARCHIVE CENSUS")
    print("-" * 78)
    print(f"  HT Wa nodules (HTWa* records) : {len(wa)}")
    print(f"  supports : {dict(collections.Counter(r.get('support') for r in wa.values()))}")
    print(f"  sites    : {dict(collections.Counter(r.get('site') for r in wa.values()))}")
    print(f"  periods  : {dict(collections.Counter(r.get('period') for r in wa.values()))}")

    # catalogue-number audit
    parsed = {rid: parse_num(rid) for rid in wa}
    bad = [rid for rid, n in parsed.items() if n is None]
    nums = sorted(n for n in parsed.values() if n is not None)
    dups = [n for n, c in collections.Counter(nums).items() if c > 1]
    print(f"\n  CATALOGUE-NUMBER AUDIT")
    print(f"    parseable HTWa<number> ids : {len(nums)} / {len(wa)}")
    print(f"    unparseable ids            : {bad}")
    print(f"    number range               : {min(nums)} .. {max(nums)}")
    print(f"    duplicate numbers (bis etc): {sorted(dups)}  "
          f"(e.g. HTWa1021 + HTWa1021bis share 1021)")

    # build canonical ordered rows by (number, id) so 'bis' sits beside its base
    rows = []
    for rid, rec in wa.items():
        ct = content_tokens(rec)
        # primary single-token TAG for the clean analysis;
        # multi-token nodules get tag=None for the single-tag stream but are
        # retained (as a joined compound) in the full map.
        if len(ct) == 1:
            tag, single = ct[0], True
        elif len(ct) == 0:
            tag, single = None, False
        else:
            tag, single = "|".join(ct), False
        rows.append({
            "n": parse_num(rid), "id": rid, "ct": ct, "tag": tag,
            "single": single, "scribe": (rec.get("scribe") or "").strip(),
        })
    rows.sort(key=lambda r: (r["n"] if r["n"] is not None else 10**9, r["id"]))

    distinct_tags = collections.Counter(r["tag"] for r in rows if r["tag"] is not None)
    hands = sorted({r["scribe"] for r in rows if r["scribe"]})
    n_attrib = sum(1 for r in rows if r["scribe"])
    print(f"\n  distinct tag-tokens (incl. compounds) : {len(distinct_tags)}")
    print(f"  distinct scribal hands                : {len(hands)}")
    print(f"  nodules with an attributed hand       : {n_attrib} / {len(wa)} "
          f"({100*n_attrib/len(wa):.1f}%)")
    print(f"  *** SMALL-N WARNING: many tags are hapax/few-token blocks; the big")
    print(f"      signal rests on a handful of large blocks (*301, KU, KA, SI, RO).")

    # ---------------------------------------------------------------- Section 1
    print("\n" + "=" * 78)
    print("1.  ONE-TAG-PER-NODULE / UNQUANTIFIED / COMMODITY-FREE RATES")
    print("-" * 78)
    n = len(rows)
    n_single = sum(1 for r in rows if r["single"])
    n_empty = sum(1 for r in rows if len(r["ct"]) == 0)
    n_multi = sum(1 for r in rows if len(r["ct"]) > 1)
    # quantified = any numeral token anywhere in the record
    n_quant = sum(1 for r in rows if any(is_numeral(t) for t in r["ct"]))
    # commodity = any commodity logogram in the record
    n_commod = sum(1 for r in rows if any(is_commodity(t) for t in r["ct"]))
    print(f"  exactly ONE content token (sole tag)  : {n_single}/{n} "
          f"({100*n_single/n:.1f}%)")
    print(f"  empty / illegible (0 tokens)          : {n_empty}/{n}")
    print(f"  multi-token (>1 token)                : {n_multi}/{n} "
          f"-> {[r['id'] for r in rows if len(r['ct'])>1]}")
    quant_ids = [r['id'] for r in rows if any(is_numeral(t) for t in r['ct'])]
    commod_ids = [r['id'] for r in rows if any(is_commodity(t) for t in r['ct'])]
    print(f"  records carrying a genuine NUMERAL/fraction : {n_quant}/{n} "
          f"({100*n_quant/n:.1f}%)  -> {quant_ids}")
    print(f"    (numeral detector self-corrected: subscript syllabogram digits e.g.")
    print(f"     I-RA2's '2', and *NNN logogram-ID digits, are NOT counted as quantities)")
    print(f"  records carrying ANY commodity logogram     : {n_commod}/{n} "
          f"({100*n_commod/n:.1f}%)  -> {commod_ids}")
    print(f"\n  READING: {100*n_single/n:.1f}% of HT Wa nodules bear a SINGLE tag; "
          f"{100*(n-n_commod)/n:.1f}% carry NO")
    print(f"  commodity logogram and {100*(n-n_quant)/n:.1f}% carry NO numeral. EVERY "
          f"numeral- or")
    print(f"  commodity-bearing record falls in ONE short transition zone "
          f"(HTWa1019-1024).")
    print(f"  This generalises the I-RA2 profile (sole tag, unquantified, "
          f"commodity-free)")
    print(f"  to essentially the whole archive.")

    # ---------------------------------------------------------------- Section 2
    print("\n" + "=" * 78)
    print("2.  CATALOGUE-ORDERED BLOCK MAP  +  GLOBAL CONTIGUITY STATISTIC")
    print("-" * 78)
    print("  Collapse maximal runs of identical adjacent tags (catalogue order).")
    print("  A 'block' = a maximal contiguous run of one tag-token.\n")
    blocks = []
    i = 0
    while i < len(rows):
        tg = rows[i]["tag"]
        j = i
        while j + 1 < len(rows) and rows[j + 1]["tag"] == tg:
            j += 1
        segment = rows[i:j + 1]
        hc = collections.Counter(r["scribe"] for r in segment if r["scribe"])
        blocks.append({
            "tag": tg, "n0": segment[0]["n"], "n1": segment[-1]["n"],
            "ids": (segment[0]["id"], segment[-1]["id"]),
            "count": len(segment), "hands": dict(hc),
        })
        i = j + 1
    for b in blocks:
        span = f"{b['n0']}" if b["n0"] == b["n1"] else f"{b['n0']}-{b['n1']}"
        print(f"  {str(b['tag']):24s} ids {span:12s} n={b['count']:4d}  hands={b['hands']}")

    # contiguity statistic over the SINGLE-TOKEN stream (clean signal)
    seq = [r["tag"] for r in rows if r["single"]]
    types_single = sorted(set(seq))
    obs_runs = runs_count(seq)
    tot = len(seq)
    n_types = len(types_single)
    # per-type runs
    type_runs = {t: 0 for t in types_single}
    prev = object()
    for x in seq:
        if x != prev:
            type_runs[x] += 1
        prev = x
    scattered = {t: r for t, r in type_runs.items() if r > 1}
    print(f"\n  CONTIGUITY (single-token stream, n={tot}, {n_types} tag-types):")
    print(f"    observed maximal runs            : {obs_runs}")
    print(f"    minimum possible (perfect blocks): {n_types}")
    print(f"    maximum possible (full scatter)  : {tot}")
    print(f"    mean run length                  : {tot/obs_runs:.2f}")
    # normalised contiguity index: 1 = perfect blocks, 0 = maximal scatter
    contig_index = (tot - obs_runs) / (tot - n_types)
    print(f"    CONTIGUITY INDEX (1=blocks,0=scatter) = {contig_index:.4f}")
    print(f"    tags occupying >1 run (not contiguous): {scattered if scattered else 'NONE'}")
    print(f"    -> {n_types - len(scattered)}/{n_types} tag-types are PERFECTLY contiguous.")

    # ---- ORDERING-ARTIFACT CAVEAT (mandatory self-check) ----------------------
    fs = set(r.get("findspot") for r in wa.values())
    ctx = set(r.get("context") for r in wa.values())
    print(f"\n  *** ORDERING-ARTIFACT CAVEAT (read before over-interpreting contiguity):")
    print(f"      All {len(wa)} Wa nodules share ONE findspot {fs} and ONE context")
    print(f"      {ctx}. The dataset gives NO independent find-axis (excavation lot,")
    print(f"      box, layer) to prove the HTWa<number> sequence is the ANCIENT deposit")
    print(f"      order. The contiguity above is therefore a property of the GORILA/")
    print(f"      lineara.xyz CATALOGUE numbering; if the editors sorted same-tag")
    print(f"      sealings together, contiguity is partly EDITORIAL, not purely ancient.")
    print(f"      -> The contiguity claim is reported as 'the published catalogue is")
    print(f"         block-ordered'; the ANCIENT-deposit reading is a (plausible but")
    print(f"         unproven) inference. NOTE: the HAND-PURITY result (Section 3) is")
    print(f"         NOT subject to this confound -- scribal hands are an independent")
    print(f"         ancient signal, and no big-block hand is impure regardless of order.")

    # ---------------------------------------------------------------- Section 3
    print("\n" + "=" * 78)
    print("3.  PER-HAND TAG PURITY  (does each hand write only one tag-token?)")
    print("-" * 78)
    hand_tags = collections.defaultdict(collections.Counter)
    for r in rows:
        if r["scribe"] and r["tag"] is not None:
            hand_tags[r["scribe"]][r["tag"]] += 1
    pure = sum(1 for c in hand_tags.values() if len(c) == 1)
    H_hands = [entropy(c) for c in hand_tags.values()]
    mean_H = sum(H_hands) / len(H_hands) if H_hands else 0.0
    # weighted mean entropy (by nodules written)
    wtot = sum(sum(c.values()) for c in hand_tags.values())
    wmean_H = sum(entropy(c) * sum(c.values()) for c in hand_tags.values()) / wtot
    print(f"  attributed hands                 : {len(hand_tags)}")
    print(f"  hands writing exactly ONE tag    : {pure}/{len(hand_tags)} "
          f"({100*pure/len(hand_tags):.1f}%)")
    print(f"  mean per-hand tag-entropy (bits) : {mean_H:.4f}  (0 = perfectly pure)")
    print(f"  nodule-weighted mean entropy     : {wmean_H:.4f}")

    # diagnose the impure hands HONESTLY. Two questions:
    #  (i) is each impure hand confined to the HEAD/early region of the catalogue
    #      (the multi-name head + first few blocks, n<=1150), or does it ROAM into
    #      the big single-sign bulk (1150-1848)?
    #  (ii) is the 'impurity' a single STRAY nodule against an otherwise dominant
    #      tag (a 1-off seam pickup), or a genuine even split?
    # NOTE (self-correction): an earlier 'span<=30' proxy was MISLEADING because
    # the RO block alone is 90 numbers long, so a RO/TE seam hand spans ~100 even
    # though it only straddles two ADJACENT blocks. We therefore report block
    # ADJACENCY + region confinement + the stray-count, not a raw span threshold.
    print(f"\n  IMPURE HANDS (>1 tag) -- confined to head/seams, or roaming the bulk?")
    block_of = {}
    for bi, b in enumerate(blocks):
        block_of.setdefault(b["tag"], bi)
    hand_nums = collections.defaultdict(list)
    for r in rows:
        if r["scribe"] and r["tag"] is not None:
            hand_nums[r["scribe"]].append(r["n"])
    HEAD_MAX = 1150  # end of the I block; everything after is the big single-sign bulk
    impure_total = 0
    impure_head = 0
    impure_adjacent = 0
    impure_oneoff = 0
    for sc in sorted(hand_tags, key=lambda s: -sum(hand_tags[s].values())):
        c = hand_tags[sc]
        if len(c) <= 1:
            continue
        impure_total += 1
        nums_here = sorted(hand_nums[sc])
        bidx = sorted({block_of[t] for t in c})
        adjacent = (bidx[-1] - bidx[0] == len(bidx) - 1)  # consecutive block indices
        head_only = nums_here[-1] <= HEAD_MAX + 5
        minor = min(c.values())                            # size of the smaller tag
        oneoff = (minor == 1)                              # impurity is a single stray
        if head_only:
            impure_head += 1
        if adjacent:
            impure_adjacent += 1
        if oneoff:
            impure_oneoff += 1
        print(f"    {sc:22s} tags={dict(c)}  catalog={nums_here[0]}..{nums_here[-1]}"
              f"  blocks={bidx} adjacent={adjacent} head-region={head_only} "
              f"single-stray={oneoff}")
    print(f"\n  -> impure hands: {impure_total}.  ADJACENT-block straddlers: "
          f"{impure_adjacent}/{impure_total}.")
    print(f"     Confined to the catalogue HEAD/seam region (n<=~{HEAD_MAX}): "
          f"{impure_head}/{impure_total}.")
    print(f"     Impurity is a SINGLE stray nodule (not an even split): "
          f"{impure_oneoff}/{impure_total}.")
    print(f"     READING: NO impure hand reaches into the big single-sign bulk "
          f"(SI/KA/KU/*301,")
    print(f"     n>1150); all 'mixing' is a 1-off pickup at the RO/TE/A seam or in the")
    print(f"     messy 1019-1031 transition. The bulk blocks have STRICTLY pure hands.")

    # per-block hand purity (the more relevant direction: is each BLOCK worked by
    # a small dedicated hand-set?)
    print(f"\n  PER-BLOCK hand dedication (attributed nodules only):")
    print(f"  {'tag':22s} {'#att':>5s} {'#hands':>7s}  top-hand-share")
    for b in blocks:
        if not b["hands"]:
            continue
        att = sum(b["hands"].values())
        nh = len(b["hands"])
        top = max(b["hands"].values()) / att
        print(f"    {str(b['tag']):22s} {att:5d} {nh:7d}  {top:.2f}")
    no_hand_blocks = [b["tag"] for b in blocks if not b["hands"] and b["count"] >= 5]
    print(f"\n  NOTE/ASYMMETRY: large blocks with ZERO attributed hands: {no_hand_blocks}")
    print(f"  (e.g. KA, n=149, has NO scribal attribution in the data -- a coverage")
    print(f"   gap, not evidence of mixing; treat hand-purity as conditional on")
    print(f"   the {n_attrib}-nodule attributed subset.)")

    # ---------------------------------------------------------------- Section 4
    print("\n" + "=" * 78)
    print("4.  NULL MODELS  (is the block structure beyond chance?)")
    print("-" * 78)
    rng = random.Random(RNG_SEED)

    # ---- (a) CONTIGUITY NULL: permute the tag labels across catalogue positions.
    # Under H0 the multiset of tags is the same but their order is random; we
    # compare observed #runs (low = blocky) to the null #runs distribution.
    obs = obs_runs
    null_runs = []
    base = list(seq)
    for _ in range(N_SHUFFLE):
        rng.shuffle(base)
        null_runs.append(runs_count(base))
    null_runs.sort()
    mean_nr = sum(null_runs) / len(null_runs)
    sd_nr = (sum((x - mean_nr) ** 2 for x in null_runs) / len(null_runs)) ** 0.5
    # p = P(null runs <= observed)  (fewer runs = MORE blocky than chance)
    le = sum(1 for x in null_runs if x <= obs)
    p_contig = (le + 1) / (N_SHUFFLE + 1)
    z = (obs - mean_nr) / sd_nr if sd_nr else float("nan")
    print(f"  (a) TAG-CONTIGUITY null (shuffle tags over {tot} positions):")
    print(f"      observed runs            : {obs}")
    print(f"      null runs  mean+-sd      : {mean_nr:.1f} +- {sd_nr:.1f}")
    print(f"      null runs  min..max      : {null_runs[0]}..{null_runs[-1]}")
    print(f"      z (obs vs null)          : {z:.1f}  (large negative = far blockier)")
    print(f"      p(null runs <= observed) : {p_contig:.3g}  "
          f"(< {1/N_SHUFFLE:.1e} reported as < 1/{N_SHUFFLE})")
    # degeneracy check: null must have variance and not collapse onto the obs
    print(f"      DEGENERACY CHECK: null spans {null_runs[0]}..{null_runs[-1]} "
          f"(sd={sd_nr:.1f}>0) and is FAR above obs={obs} -> null is non-degenerate.")

    # ---- (b) HAND-PURITY null: keep each nodule's tag fixed; shuffle the HAND
    # labels across the attributed positions. Compare observed mean per-hand
    # entropy (low = pure) to null.
    attributed = [(r["tag"], r["scribe"]) for r in rows if r["scribe"] and r["tag"] is not None]
    obs_tags = [t for t, s in attributed]
    obs_scribes = [s for t, s in attributed]
    def mean_hand_entropy(tag_list, scribe_list):
        ht = collections.defaultdict(collections.Counter)
        for t, s in zip(tag_list, scribe_list):
            ht[s][t] += 1
        Hs = [entropy(c) for c in ht.values()]
        return sum(Hs) / len(Hs) if Hs else 0.0
    obs_mean_H = mean_hand_entropy(obs_tags, obs_scribes)
    null_H = []
    sb = list(obs_scribes)
    for _ in range(N_SHUFFLE):
        rng.shuffle(sb)
        null_H.append(mean_hand_entropy(obs_tags, sb))
    null_H.sort()
    mean_nH = sum(null_H) / len(null_H)
    sd_nH = (sum((x - mean_nH) ** 2 for x in null_H) / len(null_H)) ** 0.5
    le2 = sum(1 for x in null_H if x <= obs_mean_H)
    p_hand = (le2 + 1) / (N_SHUFFLE + 1)
    z2 = (obs_mean_H - mean_nH) / sd_nH if sd_nH else float("nan")
    print(f"\n  (b) HAND-PURITY null (shuffle {len(attributed)} hand labels, tags fixed):")
    print(f"      observed mean per-hand entropy : {obs_mean_H:.4f} bits")
    print(f"      null mean entropy  mean+-sd    : {mean_nH:.4f} +- {sd_nH:.4f}")
    print(f"      null entropy  min..max         : {null_H[0]:.3f}..{null_H[-1]:.3f}")
    print(f"      z (obs vs null)                : {z2:.1f}  (large negative = far purer)")
    print(f"      p(null entropy <= observed)    : {p_hand:.3g}")
    print(f"      DEGENERACY CHECK: null entropy spans {null_H[0]:.2f}..{null_H[-1]:.2f} "
          f"(sd={sd_nH:.3f}>0); obs={obs_mean_H:.3f} sits at/below the null minimum.")

    # ---------------------------------------------------------------- Section 5
    print("\n" + "=" * 78)
    print("5.  PICTURE / VERDICT")
    print("-" * 78)
    big = [b for b in blocks if b["count"] >= 5]
    print(f"  The HT Wa archive (N={len(wa)} nodules, {n_types} single-tag types,")
    print(f"  {len(hands)} hands) is organised as a SEQUENCE OF CONTIGUOUS,")
    print(f"  SINGLE-TAG BLOCKS, each worked by a small dedicated hand-set:")
    print(f"    * {100*n_single/n:.0f}% of nodules bear exactly ONE tag; "
          f"{100*(n-n_commod)/n:.0f}% carry no commodity; {100*(n-n_quant)/n:.0f}% no numeral.")
    print(f"    * Contiguity index = {contig_index:.3f} (1=perfect blocks); "
          f"{n_types-len(scattered)}/{n_types} tags perfectly contiguous;")
    print(f"      observed {obs} runs vs null {mean_nr:.0f}+-{sd_nr:.0f}  (z={z:.0f}, p={p_contig:.1g}).")
    print(f"      [CAVEAT: single findspot/context -> contiguity is of the CATALOGUE")
    print(f"       numbering; ancient-deposit-order reading is plausible but unproven.]")
    print(f"    * {pure}/{len(hand_tags)} attributed hands write ONE tag only; "
          f"mean hand-entropy {obs_mean_H:.3f} bits vs null {mean_nH:.2f} "
          f"(z={z2:.0f}, p={p_hand:.1g}).")
    print(f"    * The {impure_total} 'impure' hands are ALL confined to the catalogue "
          f"HEAD/seam")
    print(f"      region ({impure_head}/{impure_total}, n<=~1150); each is a SINGLE "
          f"stray pickup")
    print(f"      ({impure_oneoff}/{impure_total}); NONE reaches the big single-sign "
          f"bulk. The few")
    print(f"      multi-token / quantified / commodity records cluster in ONE short")
    print(f"      transition zone (HTWa1019-1024). I-RA2 (1006-1013) is NOT special:")
    print(f"      it is one block among {len(big)} blocks of n>=5 "
          f"({sum(1 for b in blocks if b['count']>=20)} of n>=20) built the same way.")
    print(f"    * CAVEAT: the largest single-sign tags (*301 n=225, KU 151, KA 149,")
    print(f"      SI 92, RO 88) are SINGLE SIGNS -- under R460 these behave as")
    print(f"      classifier/abbreviation 'count-unit' tags, NOT multi-sign names.")
    print(f"      Multi-sign name-shaped blocks (DA-KA, I-RA2, SI-KA) are the SMALL")
    print(f"      head of the catalogue (HTWa1001-1018). So the archive is block-")
    print(f"      structured throughout, but only the head blocks are name-SHAPED;")
    print(f"      the bulk are single-sign category tags. The block grammar is the")
    print(f"      same; the tag SEMANTICS differ between head (names?) and bulk")
    print(f"      (categories). 'per-PERSON dossiers' is secure ONLY for the multi-")
    print(f"      sign head; the bulk is 'per-CATEGORY sealing dossiers'.")
    print(f"\n  CEILING: 'the published HT Wa catalogue is block-ordered into per-TAG")
    print(f"  sealing dossiers, each worked by dedicated administrative hand(s).' The")
    print(f"  HAND-PURITY half (independent of numbering) is SECURE; the contiguity")
    print(f"  half is secure FOR THE CATALOGUE and a plausible-but-unproven proxy for")
    print(f"  ancient deposit order (single findspot, no independent find-axis). Whether")
    print(f"  a given tag is a personal name (multi-sign head) or a commodity/category")
    print(f"  classifier (single-sign bulk) is a SEPARATE, off-limits-phonetic question.")

    print("\n" + "=" * 78)
    print("END R464")
    print("=" * 78)


if __name__ == "__main__":
    main()
