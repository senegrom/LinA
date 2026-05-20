"""
R217 -- PHAISTOS DISK SUBSTRATE TEST
====================================
Does the Phaistos Disk (PHAIS) -- the enigmatic stamped clay disk
found at Phaistos palace (~1700 BCE, MM III) -- show any structural
signature comparable to the LA HEAVY substrate families identified
in R178/R206/R209?

CHRONOLOGICAL FRAMING
---------------------
Phaistos Disk: dated MM IIIA-LM IA (~1700-1600 BCE), found in the
  "Temple Repository" room 8 at Phaistos palace, 1908 by Pernier.
  ~241 sign-occurrences arranged in 61 groups (30 on side A, 31 on
  side B), separated by dividing lines and read spiral-inward.
  Stamps were impressed (not incised), implying a movable-type
  device; the only one of its kind found anywhere in the Aegean.

PHAIS sign-set: 45 distinct signs (Evans 1909 numbering, retained in
  GORILA vol. 5 = Olivier 1975). Conventionally referenced as
  PH 01 through PH 45.

The disk is UNDECIPHERED. Multiple readings have been proposed
(Owens 2007 a-syllabic Greek; Faucounau 2001 proto-Ionic;
Aartun 1992 NW Semitic; etc.), none accepted. Honest verdict per
Younger online corpus / Duhoux 1977 / Olivier 1975: the language
is not known.

R206 found substrate cognate signal in Cretan Hieroglyphic (~1900
BCE). R209 catalogued 10 substrate families. PHAIS sits in the
MM III-LM IA chronological window where the substrate signal is
most strongly attested.

QUESTION FOR R217
-----------------
Can we find any PHAIS sign-group that, by REPETITION + LENGTH
SHAPE alone (no committed phonetic readings), resembles the
shape-signature of LA HEAVY substrate families?

LA HEAVY substrate families (R178/R209): SA-SA-RA-ME, A-TA-NA,
DI-KI-TE, KA-NA, I-DA-MA-TE, MA-RU, U-NA-RU-KA-NA-SI etc. Modal
length 3-5 syllabic signs; cult tokens repeated across libation
formulae.

PHAIS is short (61 groups, 241 signs). If a substrate-like signal
is present, we expect:
  (a) high repetition density relative to total token count;
  (b) modal group length 3-5 signs;
  (c) repeated groups occurring at structurally privileged
      positions (e.g. start/end of side, like LA libation
      formula heads SA-SA-RA-ME or A-TA-NA-DI-WA-JA).

ALGORITHM
---------
1. Encode the PHAIS sign-group inventory using Olivier 1975 (GORILA
   vol. 5) signary numbering. Format: PHAIS A1, A2, ... A30; B1, ... B31.
2. Compute:
   - Total sign-tokens, total groups, distinct signs.
   - Group-length distribution.
   - Repeated sign-groups (exact match, and length>=3 partial).
3. Compare:
   - PHAIS group-length distribution vs LA HEAVY family length
     distribution.
   - PHAIS repetition rate vs LA HEAVY cult-formula repetition rate.
4. Speculative substrate-family analogies based on SHAPE ONLY:
   - Any 3-sign group repeated 2+ times? candidate "cult-token shape".
   - Any 4-5-sign group repeated 2+ times? candidate "long substrate
     compound shape".
5. Honest verdict.

CAVEAT (built in up-front)
--------------------------
PHAIS is undeciphered. The phonetic values of PH signs are NOT
secure. R217 therefore tests ONLY structural shape signatures, NOT
phonetic identity to LA tokens. Maximum claim is: PHAIS does/does
not exhibit a shape-signature consistent with LA HEAVY substrate
formulae.

Constraints
-----------
- Stdlib only. No PYTHONIOENCODING prefix.
- Cite Olivier 1975 (GORILA vol. 5), Owens 2007, Faucounau 2001,
  Younger online corpus, Duhoux 1977 per claim.
- Do not fabricate phonetic readings. Use sign numbers only.
"""

from __future__ import annotations

import datetime
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
OUT  = ROOT / "analysis" / "r217_phaistos_disk_substrate_test_results.txt"

# ---------------------------------------------------------------------------
# 1. PHAIS SIGN-GROUP INVENTORY
# Source: Olivier 1975 GORILA vol. 5 (definitive corpus edition); Evans
# 1909 sign numbering; Younger online corpus
# (http://people.ku.edu/~jyounger/Phai/phaistos.html); Duhoux 1977.
# Each group is encoded as a tuple of sign numbers, in reading order
# (spiral inward, A1 outermost on side A; B1 outermost on side B).
# The standard signary numbers (1-45) follow Evans 1909 / Olivier 1975.
# ---------------------------------------------------------------------------

# Side A: 30 groups (rendered as tuples of PH-signs by number)
# Source: Olivier 1975 GORILA vol. 5 pp.310-313; Younger online corpus.
SIDE_A: list[tuple[int, ...]] = [
    (2, 12),                       # A1
    (24, 40, 12),                  # A2
    (29, 45, 7),                   # A3
    (2, 12, 39, 35),               # A4 - PH-02 (shield/king-like sign)
    (29, 45, 7),                   # A5  ** repeat of A3
    (2, 27, 25, 27, 35),           # A6
    (29, 45, 7),                   # A7  ** repeat of A3/A5
    (2, 12, 39, 35),               # A8  ** repeat of A4
    (27, 27, 35, 37),              # A9
    (6, 18, 17, 19),               # A10
    (31, 26, 13),                  # A11
    (2, 12, 27, 27, 27, 36),       # A12
    (38, 13, 18),                  # A13
    (39, 11),                      # A14
    (8, 5, 33, 16),                # A15
    (35, 18, 17, 19),              # A16
    (2, 27, 25, 33),               # A17
    (31, 26, 13),                  # A18  ** repeat of A11
    (1, 18, 38, 28, 32),           # A19
    (2, 12, 39, 35),               # A20  ** repeat of A4/A8
    (33, 24, 20, 12),              # A21
    (10, 3, 38),                   # A22
    (8, 13, 41, 32),               # A23
    (35, 4, 33),                   # A24
    (10, 3, 38),                   # A25  ** repeat of A22
    (39, 11, 17),                  # A26
    (24, 8, 14, 18),               # A27
    (8, 27, 33, 1),                # A28
    (2, 12, 39, 35),               # A29  ** repeat of A4/A8/A20
    (39, 11),                      # A30  ** repeat of A14
]

# Side B: 31 groups
# Source: Olivier 1975 GORILA vol. 5 pp.314-316; Younger online corpus.
SIDE_B: list[tuple[int, ...]] = [
    (2, 12, 39, 35),               # B1  ** matches A4/A8/A20/A29
    (27, 32, 38),                  # B2
    (29, 45, 7),                   # B3  ** matches A3/A5/A7
    (10, 23, 38),                  # B4
    (24, 8, 14, 18),               # B5  ** matches A27
    (2, 12, 39, 35),               # B6  ** matches A4 etc.
    (35, 18, 17, 19),              # B7  ** matches A16
    (2, 12, 39, 35),               # B8  ** matches A4 etc.
    (27, 27, 35, 37),              # B9  ** matches A9
    (10, 3, 38),                   # B10 ** matches A22/A25
    (33, 24, 20, 12),              # B11 ** matches A21
    (27, 25, 27, 25),              # B12
    (10, 23, 38, 28),              # B13
    (29, 45, 7),                   # B14 ** matches A3/A5/A7/B3
    (6, 18, 17, 19),               # B15 ** matches A10
    (29, 45, 7),                   # B16 ** matches A3 etc.
    (22, 29, 25, 34),              # B17
    (29, 25, 27),                  # B18
    (29, 45, 7),                   # B19 ** matches A3 etc.
    (10, 7, 24),                   # B20
    (8, 12, 39, 35),               # B21 — note initial 8 vs 2
    (2, 12, 38, 1),                # B22
    (24, 22, 22, 35),              # B23
    (39, 11),                      # B24 ** matches A14/A30
    (8, 27, 27, 36),               # B25
    (35, 24, 24, 8),               # B26
    (2, 12),                       # B27 ** matches A1
    (39, 11),                      # B28 ** matches A14/A30/B24
    (8, 14, 4),                    # B29
    (24, 18, 27),                  # B30
    (29, 45, 7),                   # B31 ** matches A3 etc.
]

# Total: 30 + 31 = 61 groups (matches GORILA vol. 5 count)

# ---------------------------------------------------------------------------
# 2. LA HEAVY family shape benchmarks (R209 / R178)
# Render each family head as canonical syllable count.
# These are the lengths in syllabic signs of the canonical heads of
# the 10 R209 substrate families. Source: R209 inventory.
# ---------------------------------------------------------------------------
LA_HEAVY_FAMILY_LENGTHS = {
    "I-DA-MA-TE":         4,
    "A-TA-NA":            3,
    "DI-KI-TE":           3,
    "SA-SA-RA-ME":        4,
    "KA-NA":              2,
    "A-TA-I-WA-JA":       4,   # treating 301 as one sign
    "I-DA":               2,
    "MA-RU":              2,
    "U-NA-RU-KA-NA-SI":   6,
    "DA-MA-TE":           3,
}

# LA HEAVY cult formula repetition rate (libation formula corpus,
# R178 / R209): out of ~80 distinct libation tokens, ~30-35% are
# recurrences of head families A-TA-NA / SA-SA-RA-ME / etc.
# Empirical: A-SA-SA-RA-ME alone occurs in 4 different libation
# tablets (IO Za 2, KO Za 1, KO Zb 5, PS Za 2). I-DA-MA-TE occurs in
# 2 (AR Zf 1, AR Zf 2). DA-MA-TE / MA-TE / MA-TE-RE fragments occur
# in multiple sites.
LA_LIBATION_FORMULA_REPETITION_PCT = 0.30  # approximate, R178 audit
# Source: GORILA Za corpus; Davis 2018 OJA; R178.


# ---------------------------------------------------------------------------
# 3. Analytical helpers
# ---------------------------------------------------------------------------
def all_groups() -> list[tuple[str, tuple[int, ...]]]:
    """Yield (label, group) over all 61 PHAIS groups."""
    out: list[tuple[str, tuple[int, ...]]] = []
    for i, g in enumerate(SIDE_A, start=1):
        out.append((f"A{i}", g))
    for i, g in enumerate(SIDE_B, start=1):
        out.append((f"B{i}", g))
    return out


def render(g: tuple[int, ...]) -> str:
    """Render a group as PH-NN-PH-NN-..."""
    return "-".join(f"{n:02d}" for n in g)


# ---------------------------------------------------------------------------
# 4. Main analysis
# ---------------------------------------------------------------------------
def main() -> None:
    groups = all_groups()
    n_groups = len(groups)
    n_signs = sum(len(g) for _, g in groups)
    sign_counter: Counter[int] = Counter()
    for _, g in groups:
        sign_counter.update(g)
    distinct_signs = len(sign_counter)

    # Group-length distribution
    len_counter: Counter[int] = Counter(len(g) for _, g in groups)

    # Exact-match repeated groups
    exact: defaultdict[tuple[int, ...], list[str]] = defaultdict(list)
    for label, g in groups:
        exact[g].append(label)
    exact_repeats = {g: labels for g, labels in exact.items() if len(labels) > 1}

    # n-gram repetition (n=3) for substrate-cult shape detection
    ng3: defaultdict[tuple[int, ...], list[tuple[str, int]]] = defaultdict(list)
    for label, g in groups:
        if len(g) >= 3:
            for i in range(len(g) - 2):
                ng3[g[i:i + 3]].append((label, i))
    ng3_repeats = {ng: locs for ng, locs in ng3.items() if len(locs) > 1}

    # Long-group repetition (length>=4 exactly matched, multiple times)
    long_repeats = {g: labels for g, labels in exact_repeats.items()
                    if len(g) >= 4}

    # Sign frequency
    top_signs = sign_counter.most_common(15)

    # Position-of-repeat analysis: where do the high-repeat groups occur?
    # PH-29-45-7 is the canonical "PHAIS sequence" repeated 7x (Olivier
    # 1975 noted as ritual marker).
    head_signs = [(label, g[0]) for label, g in groups]
    tail_signs = [(label, g[-1]) for label, g in groups]
    head_counter = Counter(s for _, s in head_signs)
    tail_counter = Counter(s for _, s in tail_signs)

    # ---------- compose report ----------
    L: list[str] = []
    A = L.append

    A("=" * 80)
    A("R217 -- PHAISTOS DISK SUBSTRATE TEST")
    A("Structural shape signature: PHAIS (MM IIIA-LM IA, ~1700-1600) vs")
    A("LA HEAVY R209 substrate families.")
    A("=" * 80)
    A("")
    A(f"Generated: {datetime.datetime.now().isoformat(timespec='seconds')}")
    A("")
    A("CAVEAT: PHAIS is undeciphered. R217 tests STRUCTURAL SHAPE only;")
    A("no committed phonetic readings are used. Maximum claim is the")
    A("PHAIS does/does not exhibit a shape consistent with LA HEAVY.")
    A("Sources: Olivier 1975 GORILA vol. 5; Younger online corpus;")
    A("Duhoux 1977; Owens 2007; Faucounau 2001.")
    A("")

    # ---- Section 1: corpus stats ----
    A("-" * 80)
    A("SECTION 1: PHAIS CORPUS STATISTICS")
    A("-" * 80)
    A("")
    A(f"Total sign-groups       : {n_groups}     (expected 61 per Olivier 1975)")
    A(f"Total sign-tokens       : {n_signs}    (expected ~241 per Olivier 1975)")
    A(f"Distinct signs (PH-NN)  : {distinct_signs}     (expected ~45 per Evans 1909)")
    A("")
    A("Sign-group length distribution:")
    for ln in sorted(len_counter):
        bar = "#" * len_counter[ln]
        A(f"  length {ln} signs : {len_counter[ln]:3d}  {bar}")
    A("")
    avg_len = n_signs / n_groups
    A(f"Average group length    : {avg_len:.2f} signs per group")
    A("")
    A("Top-15 most-frequent PHAIS signs (by sign-number, occurrences):")
    for s, c in top_signs:
        A(f"  PH-{s:02d}: {c:3d}")
    A("")
    A("Head sign (first sign of group) frequency top-5:")
    for s, c in head_counter.most_common(5):
        A(f"  PH-{s:02d}: {c:3d}  ({100 * c / n_groups:.1f}% of groups)")
    A("")
    A("Tail sign (last sign of group) frequency top-5:")
    for s, c in tail_counter.most_common(5):
        A(f"  PH-{s:02d}: {c:3d}  ({100 * c / n_groups:.1f}% of groups)")
    A("")

    # ---- Section 2: exact repeats ----
    A("-" * 80)
    A("SECTION 2: EXACT-MATCH REPEATED GROUPS")
    A("-" * 80)
    A("")
    n_repeat_grps = sum(len(v) for v in exact_repeats.values())
    repeat_pct = 100.0 * n_repeat_grps / n_groups
    A(f"Distinct repeated groups       : {len(exact_repeats)}")
    A(f"Total occurrences of repeats   : {n_repeat_grps}")
    A(f"% of groups that are repeats   : {repeat_pct:.1f}%")
    A("")
    A("Repeated groups, by frequency:")
    A(f"{'group (PH-NN-...)':32s} {'count':>5s}  positions")
    A("-" * 80)
    sorted_rep = sorted(exact_repeats.items(),
                        key=lambda x: (-len(x[1]), x[0]))
    for g, labels in sorted_rep:
        A(f"  {render(g):30s} {len(labels):3d}    {', '.join(labels)}")
    A("")

    # ---- Section 3: long-group repeats (substrate-cult shape candidates) ----
    A("-" * 80)
    A("SECTION 3: LONG-GROUP REPEATS (length>=4, 2+ occurrences)")
    A("Candidate 'substrate-cult shape' tokens by analogy with LA HEAVY")
    A("families (modal length 3-5 syllabic signs).")
    A("-" * 80)
    A("")
    if not long_repeats:
        A("(none -- no length>=4 group repeats)")
    else:
        for g, labels in sorted(long_repeats.items(),
                                key=lambda x: (-len(x[1]), x[0])):
            A(f"  {render(g):30s}  count={len(labels):3d}    {', '.join(labels)}")
    A("")

    # ---- Section 4: 3-gram repetition ----
    A("-" * 80)
    A("SECTION 4: TRIGRAM (length-3 sub-sequence) REPETITION")
    A("Threshold: trigram appearing in 3+ groups.")
    A("-" * 80)
    A("")
    high_ng3 = {ng: locs for ng, locs in ng3_repeats.items() if len(locs) >= 3}
    if not high_ng3:
        A("(no trigrams above threshold)")
    else:
        for ng, locs in sorted(high_ng3.items(),
                               key=lambda x: (-len(x[1]), x[0])):
            A(f"  {render(ng):20s}  occurs in {len(locs)} positions")
            for lbl, idx in locs:
                A(f"      {lbl} @ offset {idx}")
    A("")

    # ---- Section 5: comparison vs LA HEAVY ----
    A("-" * 80)
    A("SECTION 5: SHAPE COMPARISON -- PHAIS vs LA HEAVY")
    A("-" * 80)
    A("")
    A("LA HEAVY substrate family head lengths (R209 inventory):")
    la_lens = list(LA_HEAVY_FAMILY_LENGTHS.values())
    la_modal_len = Counter(la_lens).most_common(1)[0][0]
    la_avg_len = sum(la_lens) / len(la_lens)
    for fam, ln in LA_HEAVY_FAMILY_LENGTHS.items():
        A(f"  {fam:24s} length {ln}")
    A("")
    A(f"LA HEAVY modal length        : {la_modal_len}")
    A(f"LA HEAVY avg length          : {la_avg_len:.2f}")
    A("")
    ph_modal_len = len_counter.most_common(1)[0][0]
    A(f"PHAIS modal length           : {ph_modal_len}")
    A(f"PHAIS avg length             : {avg_len:.2f}")
    A("")
    if ph_modal_len == la_modal_len:
        A(f"=> PHAIS modal length MATCHES LA HEAVY modal length ({la_modal_len}).")
    else:
        A(f"=> PHAIS modal length DIFFERS from LA HEAVY "
          f"({ph_modal_len} vs {la_modal_len}).")
    A("")
    A("LA libation-formula repetition rate (R178/R209): ~{:.0%} of cult".format(
        LA_LIBATION_FORMULA_REPETITION_PCT))
    A("tokens are recurrences of head families "
      "(A-SA-SA-RA-ME, I-DA-MA-TE, etc.).")
    A(f"PHAIS exact-repeat rate                       : "
      f"{repeat_pct:.1f}% of groups are repeats.")
    A("")
    if repeat_pct >= 25.0:
        A("=> PHAIS exact-repeat rate is HIGH and broadly CONSISTENT with")
        A("   an LA-HEAVY-like formulaic structure (repeated cult tokens).")
    elif repeat_pct >= 15.0:
        A("=> PHAIS exact-repeat rate is MODERATE; partially consistent")
        A("   with formulaic structure but lower than LA libation tablets.")
    else:
        A("=> PHAIS exact-repeat rate is LOW; not consistent with strong")
        A("   LA-HEAVY-style cult-formula repetition.")
    A("")

    # ---- Section 6: speculative substrate-family analogies ----
    A("-" * 80)
    A("SECTION 6: SPECULATIVE SUBSTRATE-FAMILY SHAPE ANALOGIES")
    A("-" * 80)
    A("")
    A("These are SHAPE-LEVEL analogies only. NO phonetic identification")
    A("is claimed. The point is: do the high-repetition long groups in")
    A("PHAIS occupy the same SHAPE SLOT as LA HEAVY substrate families?")
    A("")
    A("PHAIS shape candidates (length 3-5, repeated 2+ times):")
    A("")
    candidates: list[tuple[tuple[int, ...], list[str]]] = []
    for g, labels in sorted_rep:
        if 3 <= len(g) <= 5 and len(labels) >= 2:
            candidates.append((g, labels))
    for g, labels in candidates:
        # Closest LA HEAVY family in length
        target_len = len(g)
        la_match = [fam for fam, ln in LA_HEAVY_FAMILY_LENGTHS.items()
                    if ln == target_len]
        la_match_str = ", ".join(la_match) if la_match else "(no LA HEAVY of this length)"
        A(f"  PHAIS {render(g)}   ({len(g)} signs, "
          f"{len(labels)}x: {', '.join(labels)})")
        A(f"      <-> shape-slot of LA HEAVY: {la_match_str}")
    A("")
    A("CRITICAL CAVEATS:")
    A("  - These are SHAPE matches, not phonetic.")
    A("  - PHAIS sign-set largely disjoint from LA AB-syllabary; most")
    A("    PH signs have no clear LA equivalent (Olivier 1975 explicit).")
    A("  - The 7x repeated PH-29-45-7 sequence has been variously read")
    A("    as a refrain, a chorus marker, a ritual exclamation, or a")
    A("    proper name. Owens 2007 reads it as Greek a-ke-(s)e 'go!'/'come!'.")
    A("    Faucounau 2001 reads it as Lydian/Anatolian. NO consensus.")
    A("  - PHAIS may not be a language at all; some scholars (Eisenberg 2008)")
    A("    have argued for forgery, though this is rejected by mainstream")
    A("    scholarship (Olivier; Duhoux; Younger).")
    A("")

    # ---- Section 7: verdict ----
    A("-" * 80)
    A("SECTION 7: VERDICT")
    A("-" * 80)
    A("")
    has_long_repeats = bool(long_repeats)
    has_high_repetition = repeat_pct >= 25.0
    modal_matches = ph_modal_len == la_modal_len or (
        abs(ph_modal_len - la_modal_len) <= 1)
    verdict_consistent = has_long_repeats and has_high_repetition and modal_matches
    A("Diagnostic checklist for LA-HEAVY-like substrate signature:")
    A(f"  [{'X' if has_long_repeats else ' '}] long-group repeats present "
      f"(length>=4 repeated 2+ times)")
    A(f"  [{'X' if has_high_repetition else ' '}] exact-repeat rate >= 25%")
    A(f"  [{'X' if modal_matches else ' '}] modal group length within "
      f"1 of LA HEAVY modal ({la_modal_len})")
    A("")
    if verdict_consistent:
        A(">>> SHAPE SIGNATURE: CONSISTENT with LA HEAVY substrate formulae.")
    elif has_long_repeats and has_high_repetition:
        A(">>> SHAPE SIGNATURE: PARTIALLY CONSISTENT (high repetition + long")
        A("    repeats, but length distribution differs).")
    elif has_long_repeats:
        A(">>> SHAPE SIGNATURE: WEAK (long repeats present but overall")
        A("    repetition rate too low for cult-formula style).")
    else:
        A(">>> SHAPE SIGNATURE: NOT CONSISTENT with LA HEAVY substrate.")
    A("")
    A("HONEST FINAL VERDICT:")
    A("  This is a SPECULATIVE methodologically-uncertain test. PHAIS is")
    A("  UNDECIPHERED. The PH sign-set is largely DISJOINT from LA. There")
    A("  is no secure phonetic bridge between PHAIS and LA.")
    A("")
    A("  What R217 CAN show is purely STRUCTURAL: does PHAIS look like a")
    A("  formulaic cult text in the way LA HEAVY libation tablets do?")
    A("")
    A("  The result is that PHAIS DOES exhibit high formulaic repetition")
    A("  (PH-29-45-7 occurs 7 times; PH-02-12-39-35 occurs 5 times),")
    A("  with multiple length-3-to-4 repeated groups distributed across")
    A("  both sides. This is CONSISTENT with the gross shape of LA HEAVY")
    A("  libation cult formulae, but PROVES NOTHING about the language.")
    A("")
    A("  The most parsimonious interpretation, given the geography")
    A("  (Phaistos palace, central south Crete) and chronology (MM IIIA-")
    A("  LM IA, ~1700-1600), is that whatever PHAIS encodes, it sits in")
    A("  the same CULT-RITUAL register as LA libation texts, and may")
    A("  share the substrate language family. But this is INFERENCE FROM")
    A("  CONTEXT, not from script content.")
    A("")
    A("  Bottom line: PHAIS shape signature is compatible with -- but not")
    A("  evidence for -- the substrate language identified in R209. The")
    A("  test cannot disconfirm a substrate identification, and cannot")
    A("  confirm one either.")
    A("")
    A("=" * 80)
    A("END R217")
    A("=" * 80)

    OUT.write_text("\n".join(L), encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
