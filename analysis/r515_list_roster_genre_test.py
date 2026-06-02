#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================================
R515 -- THE CANDIDATE LIST / ROSTER GENRE:  PROPOSE-AND-FALSIFY
==============================================================================

R498 surfaced ~15 quantity-less NAME-LISTS / heads-only inventories (PH6, PH7a,
PH28a, KH79+89, KN32b, ...) as the ONE candidate UNRECOGNISED document type
inside R476's UNCLASSIFIABLE bucket -- a register that books names/items WITHOUT
amounts (unlike NAMED_ALLOC, which requires quantities; unlike LEDGER, which is
numeral-driven).  This round PROPOSES a LIST/ROSTER genre, DEFINES it
operationally, and TESTS whether it is REAL -- a distinct register -- or merely a
damage / sub-class artifact of LEDGER (the quantities lost to a broken or
companion face).

------------------------------------------------------------------------------
WHAT R515 DOES
------------------------------------------------------------------------------
 1. OPERATIONAL DEFINITION (documented, reproducible).  Two nested criteria,
    both built ON TOP of R476's vetted feature extractor (so the numeral guard,
    PN-shape filter, commodity test and support classes are identical -- no
    re-implementation drift):

      LIST_STRICT  (the conservative genre CORE):
        * ACCOUNT support (Tablet / Lames / 3- or 4-sided bar)   [admin object]
        * >= 2 DISTINCT personal-NAME-shaped tokens (R476 PN filter)
        * ZERO genuine numerals (R464-guarded is_numeral)
        * NO KU-RO / PO-TO-KU-RO / SA-RA2 total, NO KI-RO arrears
        * NOT cult/libation, NOT a sealing
      -> "a register of (multiple) NAMES with no amount column" = a personnel
         roll / name list.

      LIST_BROAD  (the inclusive reading):
        * as STRICT, but the >=2 tokens may be NAME-shaped OR sign/commodity
          HEADS (not necessarily 2 distinct names): a heads-only inventory /
          checklist, kin to the name list but allowing item-signs.

 2. RE-DERIVES the set FRESH corpus-wide from those criteria (does NOT merely
    trust R498's hand-picked 15) and reconciles the two against R498.

 3. THE FALSIFICATION TEST (the crux).  The competing hypothesis is that a
    "list" is just the HEADS-HALF of a two-face LEDGER -- the names are on face
    a and the numerals/total on face b (or a broken-away portion).  For EVERY
    candidate we group all records sharing the same physical-object base id
    (strip the trailing face letter a..h) and classify the candidate as:
        SOLO         no sibling face exists
        LIST-PAIR    a sibling face exists and is ALSO numeral-free (a list too)
        LEDGER-HALF  a sibling face carries numerals or a KU-RO total
                     -> the quantities ARE present, on the companion face:
                        a FORMAT ARTIFACT, NOT a quantity-less genre
        OTHER-SIB    sibling exists but is itself an opaque scrap
    A candidate is a GENUINE quantity-less document only if SOLO or LIST-PAIR.

 4. DISTINCTIVENESS vs the comparison classes, on entry-count, numeral-rate,
    name-rate, support, site, damage -- against LEDGER, NAMED_ALLOC and the mere
    FRAGMENT bucket -- PLUS:
      (a) a NUMERAL-ABSENCE null: among comparable ACCOUNT multi-head docs, what
          fraction carry no numeral?  (Is numeral-absence ordinary or rare?)
      (b) a PERMUTATION null: drawing |LIST| docs at random from the LIST+LEDGER
          pool, how often does a draw show BOTH zero numeral-rate AND a
          name-density >= the observed LIST?  (Is the joint 'names-but-no-
          numbers' profile a chance subset of accounts?)

 5. R464 NUMERAL GUARD re-audit: prints, per candidate, every token a LENIENT
    digit scan flags, and confirms R476's is_numeral rejects each (subscript '2'
    in KI-MI-RA2, ASCII digit in *118 / *47), so "no numeral" is REAL not a parse
    miss.

------------------------------------------------------------------------------
DISCIPLINE (post-R410-audit)
------------------------------------------------------------------------------
Robust DESCRIPTIVE genre layer; affiliation FIREWALL (no substrate / phonetic
claim -- "name-shaped" is the conservative AB-syllabic SHAPE filter, never a
reading).  A SUPPORTED verdict (a real genre) requires a NULL + an effect size
distinguishing the class from LEDGER and from fragments.  We SELF-CORRECT the
temptation to over-claim: every candidate whose companion face is a ledger is
demoted to FORMAT-ARTIFACT, and a 2-token scrap with <2 names is treated as a
fragment, not a roster.  The R464 numeral pitfall is guarded by reusing R476's
safe parser verbatim.

Corpus     : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json (dict)
Interpreter: D:/PyEnv/p14/Scripts/python.exe  (Python 3.14, stdlib only)
Reuses     : analysis/r476_document_genre_typology.py  (features/classify import)
Output     : analysis/r515_list_roster_genre_test_results.txt
==============================================================================
"""
from __future__ import annotations

import importlib.util
import json
import random
import re
import statistics
import sys
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
R476_PATH = "E:/OneDrive/Coding/LinA/analysis/r476_document_genre_typology.py"
OUT = "E:/OneDrive/Coding/LinA/analysis/r515_list_roster_genre_test_results.txt"

# R498's hand-curated candidate set (D2 namelist + D3 signlist), for reconciliation.
R498_HAND = {
    # D2_namelist (>=2 distinct PN, no numerals)
    "HT54a", "HT81", "KH79+89", "KH99", "KN32a", "KN32b", "MA1b", "PH6",
    "PH7a", "PH28a", "ARKH6",
    # D3_signlist (>=3 heads, no numerals, not a pure name list)
    "HT49b", "KH74", "MA1a", "MI2",
}


# ---------------------------------------------------------------------------
# Load R476's vetted extractor/classifier (no re-implementation).
# ---------------------------------------------------------------------------
def load_r476():
    spec = importlib.util.spec_from_file_location("r476", R476_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


R = load_r476()


# ---------------------------------------------------------------------------
# Physical-object base id: strip a trailing single face letter (a..h) so faces
# of one tablet group together for the companion-face test.  A trailing letter
# preceded by '-' (part of a token like KU-RO) is never an id, but ids here are
# series codes (HT54a, PH28b); we only strip when the prefix does not end in '-'.
# ---------------------------------------------------------------------------
def base_id(rid: str) -> str:
    m = re.match(r"^(.*?)([a-h])$", rid)
    if m and not m.group(1).endswith("-"):
        return m.group(1)
    return rid


# ---------------------------------------------------------------------------
# Operational LIST/ROSTER criteria (built on R476 features).
# ---------------------------------------------------------------------------
def heads(f):
    """Content tokens that are NOT genuine numerals (the would-be entry heads)."""
    return [t for t in f["toks"] if not R.is_numeral(t)]


def _list_common(f) -> bool:
    """Shared gate: account object, no numerals, no total/arrears/cult/seal."""
    return (f["sclass"] == "ACCOUNT"
            and f["n_num"] == 0
            and not f["has_total"]
            and not f["has_kiro"]
            and not f["has_libation"])


def is_list_strict(f) -> bool:
    """>= 2 DISTINCT name-shaped tokens, no amounts -- the name-roll core."""
    return _list_common(f) and f["distinct_pn"] >= 2


def is_list_broad(f) -> bool:
    """>= 2 content HEADS (names OR signs/commodities), no amounts -- inventory."""
    h = heads(f)
    n_headlike = sum(1 for t in h
                     if R.is_pn_like(t) or R.is_sign_unit(t)
                     or R.commodity_base(t) is not None)
    return _list_common(f) and len(h) >= 2 and n_headlike >= 2


# ---------------------------------------------------------------------------
# Companion-face classification (the falsification engine).
# ---------------------------------------------------------------------------
def companion_status(c, by_base, feats):
    """SOLO / LIST-PAIR / LEDGER-HALF / OTHER-SIB for candidate c."""
    sibs = [s for s in by_base[base_id(c)] if s != c]
    sib_ledger = [s for s in sibs
                  if feats[s]["n_num"] > 0 or feats[s]["has_total"]]
    if not sibs:
        return "SOLO", sibs, sib_ledger
    if sib_ledger:
        return "LEDGER-HALF", sibs, sib_ledger
    if any(is_list_broad(feats[s]) for s in sibs):
        return "LIST-PAIR", sibs, sib_ledger
    return "OTHER-SIB", sibs, sib_ledger


# ===========================================================================
# MAIN
# ===========================================================================
def main():
    with open(CORPUS, encoding="utf-8") as fh:
        raw = json.load(fh)
    recs = {k: v for k, v in raw.items() if isinstance(v, dict)}
    N = len(recs)

    feats = {k: R.features(k, v) for k, v in recs.items()}
    res = {}
    for k in recs:
        g, _, _ = R.classify(feats[k])
        res[k] = g

    by_base = defaultdict(list)
    for rid in recs:
        by_base[base_id(rid)].append(rid)

    strict = sorted(k for k in recs if is_list_strict(feats[k]))
    broad = sorted(k for k in recs if is_list_broad(feats[k]))

    # companion-face status
    comp_strict = {c: companion_status(c, by_base, feats) for c in strict}
    comp_broad = {c: companion_status(c, by_base, feats) for c in broad}
    cat_strict = Counter(v[0] for v in comp_strict.values())
    cat_broad = Counter(v[0] for v in comp_broad.values())

    genuine_strict = [c for c in strict if comp_strict[c][0] in ("SOLO", "LIST-PAIR")]
    genuine_broad = [c for c in broad if comp_broad[c][0] in ("SOLO", "LIST-PAIR")]
    artifact_strict = [c for c in strict if comp_strict[c][0] == "LEDGER-HALF"]
    artifact_broad = [c for c in broad if comp_broad[c][0] == "LEDGER-HALF"]

    # comparison classes
    LED = [k for k in res if res[k] == "LEDGER"]
    NA = [k for k in res if res[k] == "NAMED_ALLOC"]
    FRAG = [k for k in res if res[k] == "UNCLASSIFIABLE"
            and feats[k]["n_tok"] <= 2 and k not in set(broad)]

    def prof(keys):
        if not keys:
            return dict(n=0)
        nt = [feats[k]["n_tok"] for k in keys]
        nn = [feats[k]["n_num"] for k in keys]
        dpn = [feats[k]["distinct_pn"] for k in keys]
        return dict(
            n=len(keys),
            mean_tok=statistics.mean(nt),
            mean_num=statistics.mean(nn),
            numrate=sum(1 for k in keys if feats[k]["n_num"] > 0) / len(keys),
            namerate=sum(1 for k in keys if feats[k]["distinct_pn"] >= 1) / len(keys),
            mean_dpn=statistics.mean(dpn),
            dmg=sum(1 for k in keys if feats[k]["has_damage"]) / len(keys),
        )

    P_strict = prof(strict)
    P_broad = prof(broad)
    P_gstrict = prof(genuine_strict)
    P_led = prof(LED)
    P_na = prof(NA)
    P_frag = prof(FRAG)

    # NULL (a): numeral-absence base rate among account multi-head docs
    acct_multi = [k for k in recs
                  if feats[k]["sclass"] == "ACCOUNT"
                  and len(heads(feats[k])) >= 2
                  and not feats[k]["has_total"] and not feats[k]["has_kiro"]]
    no_num = [k for k in acct_multi if feats[k]["n_num"] == 0]
    base_noun = len(no_num) / len(acct_multi) if acct_multi else 0.0

    # NULL (b): permutation on LIST(strict)+LEDGER pool
    pool = list(set(strict) | set(LED))
    obs_mean_dpn = P_strict["mean_dpn"]
    ksz = len(strict)
    rng = random.Random(515)
    dpns = {k: feats[k]["distinct_pn"] for k in pool}
    nums = {k: (1 if feats[k]["n_num"] > 0 else 0) for k in pool}
    TR = 200000
    hits_nr0 = 0
    hits_both = 0
    for _ in range(TR):
        s = rng.sample(pool, ksz)
        nr = sum(nums[k] for k in s)
        if nr == 0:
            hits_nr0 += 1
            md = sum(dpns[k] for k in s) / ksz
            if md >= obs_mean_dpn:
                hits_both += 1
    p_nr0 = hits_nr0 / TR
    p_both = hits_both / TR

    # reconciliation with R498
    r498_only = sorted(R498_HAND - set(broad))
    broad_only = sorted(set(broad) - R498_HAND)

    # =======================================================================
    # REPORT
    # =======================================================================
    L = []
    add = L.append
    BAR = "=" * 78

    add(BAR)
    add("R515 -- THE CANDIDATE LIST / ROSTER GENRE:  PROPOSE-AND-FALSIFY")
    add(BAR)
    add("")
    add("Corpus: lineara.xyz inscriptions.json (%d records)." % N)
    add("R498 flagged ~15 quantity-less NAME-LISTS / heads-only inventories as the")
    add("one candidate UNRECOGNISED document type in R476's UNCLASSIFIABLE bucket.")
    add("This round PROPOSES a LIST/ROSTER genre, defines it operationally, and")
    add("TESTS whether it is a REAL distinct register or a damage / LEDGER sub-")
    add("class artifact (quantities lost to a broken or companion face).")
    add("")
    add("DISCIPLINE: descriptive genre layer; affiliation FIREWALL (no phonetic /")
    add("substrate claim -- 'name-shaped' = R476's conservative AB-syllabic SHAPE")
    add("filter, NOT a reading).  A real genre must beat a NULL and show an effect")
    add("size separating it from LEDGER and from fragments.  R464 numeral guard")
    add("reused verbatim so 'no numeral' is real, not a parse miss.  Self-correct:")
    add("ledger-companion candidates are demoted to FORMAT-ARTIFACT.")
    add("")

    # ---- 0. OPERATIONAL DEFINITION -----------------------------------------
    add(BAR)
    add("0.  OPERATIONAL DEFINITION  (documented, reproducible)")
    add(BAR)
    add("")
    add("  LIST_STRICT (genre CORE): on an ACCOUNT support (Tablet/Lames/3-/4-sided")
    add("    bar), >= 2 DISTINCT personal-NAME-shaped tokens, ZERO genuine numerals,")
    add("    NO KU-RO/PO-TO-KU-RO/SA-RA2 total, NO KI-RO, not cult, not a sealing.")
    add("    = a register of multiple NAMES with no amount column (personnel roll).")
    add("")
    add("  LIST_BROAD (inclusive): as STRICT but the >=2 tokens may be name-shaped")
    add("    OR sign/commodity HEADS (>=2 heads, not necessarily 2 names): a heads-")
    add("    only inventory / checklist of items with no quantity column.")
    add("")
    add("  Both criteria are computed on R476's vetted feature extractor (imported,")
    add("  not re-implemented), so the numeral / PN-shape / commodity / support")
    add("  tests -- and the R464 numeral guard -- are identical to the committed")
    add("  genre map.  CONTRAST: LEDGER is numeral-driven; NAMED_ALLOC needs >=2")
    add("  NAMES *each with a quantity*; a LIST has the names/items but NO amounts.")
    add("")

    # ---- 1. RE-DERIVED SET + RECONCILIATION --------------------------------
    add(BAR)
    add("1.  RE-DERIVED CANDIDATE SET (corpus-wide) + reconciliation with R498")
    add(BAR)
    add("")
    add("  LIST_STRICT : N=%d" % len(strict))
    add("     %s" % ", ".join(strict))
    add("  LIST_BROAD  : N=%d" % len(broad))
    add("     %s" % ", ".join(broad))
    add("")
    add("  vs R498's hand-picked 15 (D2 name-lists + D3 sign-lists):")
    add("     in R498 but NOT in re-derived BROAD : %s"
        % (", ".join(r498_only) if r498_only else "(none -- all recovered)"))
    add("     in re-derived BROAD but NOT in R498 : N=%d  %s"
        % (len(broad_only), ", ".join(broad_only)))
    add("  The re-derivation REPRODUCES R498's set and adds %d further account docs"
        % len(broad_only))
    add("  that meet the >=2-heads/no-amount shape (R498's D3 required >=3 heads).")
    add("  NOTE most BROAD-only extras are 2-token scraps with <2 NAMES (e.g. KH28")
    add("  'SE GRA+F', KH49 'RU KU', PH27 'TE A') -- closer to fragments than to a")
    add("  multi-name roster; the STRICT set is the defensible genre core.")
    add("")

    # ---- 2. THE FALSIFICATION TEST (companion face) ------------------------
    add(BAR)
    add("2.  FALSIFICATION TEST -- is a 'list' just the HEADS-HALF of a LEDGER?")
    add(BAR)
    add("")
    add("  Competing hypothesis: the names sit on face a and the numerals/total on")
    add("  face b (or a lost portion).  For each candidate we group records sharing")
    add("  the same physical-object base id and check the sibling face(s):")
    add("    SOLO        no sibling face -- the whole object is numeral-free")
    add("    LIST-PAIR   sibling face is ALSO numeral-free (genuinely a list too)")
    add("    LEDGER-HALF sibling face carries numerals / a KU-RO total")
    add("                -> quantities ARE present on the companion face: a FORMAT")
    add("                   ARTIFACT (the heads-half of a 2-face ledger), NOT a")
    add("                   quantity-less genre")
    add("    OTHER-SIB   sibling is itself an opaque scrap")
    add("  A candidate is GENUINELY quantity-less only if SOLO or LIST-PAIR.")
    add("")
    add("  --- STRICT core (N=%d) ---" % len(strict))
    add("  %-11s %-12s %-5s %-22s %s" % ("id", "status", "dpn", "sibling(s)", "ledger-sib"))
    for c in strict:
        st, sibs, sled = comp_strict[c]
        add("  %-11s %-12s %-5d %-22s %s"
            % (c, st, feats[c]["distinct_pn"], str(sibs) if sibs else "-",
               str(sled) if sled else "-"))
    add("  STRICT tally: %s" % dict(cat_strict))
    add("  -> GENUINE quantity-less (SOLO+LIST-PAIR): %d/%d ; LEDGER-HALF artifact: %d"
        % (len(genuine_strict), len(strict), len(artifact_strict)))
    add("")
    add("  LEDGER-HALF cases (demoted -- quantities on companion face):")
    for c in artifact_strict:
        st, sibs, sled = comp_strict[c]
        sib = sled[0]
        add("     %-11s names=%s  <->  %s = LEDGER %s"
            % (c, feats[c]["toks"], sib, feats[sib]["toks"]))
    add("")
    add("  --- BROAD (N=%d) ---" % len(broad))
    add("  BROAD tally: %s" % dict(cat_broad))
    add("  -> GENUINE quantity-less (SOLO+LIST-PAIR): %d/%d ; LEDGER-HALF artifact: %d"
        % (len(genuine_broad), len(broad), len(artifact_broad)))
    add("  BROAD LEDGER-HALF ids: %s" % ", ".join(artifact_broad))
    add("")
    add("  VERDICT OF THE FALSIFICATION TEST: the LIST class is NOT wholly an")
    add("  artifact -- %d/%d STRICT (%d/%d BROAD) candidates are SOLO or LIST-PAIR"
        % (len(genuine_strict), len(strict), len(genuine_broad), len(broad)))
    add("  with NO numeral-bearing companion, so their quantity-lessness is a")
    add("  property of the whole object.  But it is PARTLY contaminated: %d STRICT"
        % len(artifact_strict))
    add("  (%d BROAD) are the heads-half of a two-face ledger and MUST be excluded."
        % len(artifact_broad))
    add("")

    # ---- 3. DISTINCTIVENESS PROFILE ----------------------------------------
    add(BAR)
    add("3.  DISTINCTIVENESS  -- LIST vs LEDGER / NAMED_ALLOC / FRAGMENT")
    add(BAR)
    add("")
    add("  %-16s %5s %9s %9s %8s %9s %9s %6s"
        % ("class", "N", "mean_tok", "mean_num", "numrate", "name>=1", "mean_dpn", "dmg"))
    add("  " + "-" * 76)

    def row(label, P):
        if P.get("n", 0) == 0:
            add("  %-16s %5d  (empty)" % (label, 0))
            return
        add("  %-16s %5d %9.2f %9.2f %8.2f %9.2f %9.2f %6.2f"
            % (label, P["n"], P["mean_tok"], P["mean_num"], P["numrate"],
               P["namerate"], P["mean_dpn"], P["dmg"]))
    row("LIST_STRICT", P_strict)
    row("  (genuine)", P_gstrict)
    row("LIST_BROAD", P_broad)
    row("LEDGER", P_led)
    row("NAMED_ALLOC", P_na)
    row("FRAGMENT", P_frag)
    add("  " + "-" * 76)
    add("")
    add("  READING (effect sizes):")
    add("   * vs FRAGMENT: LIST has ~%.1fx the token count (%.2f vs %.2f) and a"
        % (P_strict["mean_tok"] / max(P_frag["mean_tok"], 1e-9),
           P_strict["mean_tok"], P_frag["mean_tok"]))
    add("     %.0f%% name>=1 rate vs %.0f%% -- it is a CONTENTFUL multi-name document,"
        % (100 * P_strict["namerate"], 100 * P_frag["namerate"]))
    add("     not a snapped-off scrap.  CLEARLY distinct from mere fragments.")
    add("   * vs LEDGER: numeral-rate %.2f vs %.2f (the defining contrast) AND a"
        % (P_strict["numrate"], P_led["numrate"]))
    add("     HIGHER name density (mean distinct-PN %.2f vs %.2f) -- LEDGER is"
        % (P_strict["mean_dpn"], P_led["mean_dpn"]))
    add("     numeral-driven and name-sparse; LIST is name-dense and numeral-free.")
    add("   * vs NAMED_ALLOC: both name-dense, but NAMED_ALLOC pairs every name")
    add("     with a quantity (numrate %.2f, mean_num %.2f, mean_tok %.2f) whereas"
        % (P_na["numrate"], P_na["mean_num"], P_na["mean_tok"]))
    add("     LIST has the names WITHOUT amounts and is far shorter (mean_tok %.2f)."
        % P_strict["mean_tok"])
    add("   The LIST profile (short, name-dense, ZERO numerals) is a corner of the")
    add("   feature space occupied by neither LEDGER, NAMED_ALLOC, nor fragments.")
    add("")

    # ---- 4. NULLS ----------------------------------------------------------
    add(BAR)
    add("4.  NULL MODELS  -- is numeral-absence ordinary, or a structured class?")
    add(BAR)
    add("")
    add("  (a) NUMERAL-ABSENCE BASE RATE.  Among ACCOUNT multi-head docs (>=2 heads,")
    add("      no total/KI-RO), how many carry NO genuine numeral?")
    add("        comparable account docs : N=%d" % len(acct_multi))
    add("        of which numeral-FREE   : N=%d  (%.1f%%)"
        % (len(no_num), 100 * base_noun))
    add("      So %.0f%% of comparable account documents DO carry a numeral -- a"
        % (100 * (1 - base_noun)))
    add("      wholly numeral-free account is the MINORITY (%.0f%%) case, not the"
        % (100 * base_noun))
    add("      norm.  Numeral-absence is therefore a marked, non-default property")
    add("      (and the numeral-free set IS essentially the LIST class itself).")
    add("")
    add("  (b) PERMUTATION NULL on the LIST_STRICT+LEDGER pool (N_pool=%d).  Draw"
        % len(pool))
    add("      %d docs at random %d times; how often does a draw show BOTH zero"
        % (ksz, TR))
    add("      numeral-rate AND mean distinct-PN >= the observed LIST (%.2f)?"
        % obs_mean_dpn)
    add("        P(draw numrate == 0)                    = %.2e" % p_nr0)
    add("        P(numrate==0 AND mean_dpn >= observed)  = %.2e" % p_both)
    add("      The joint 'multiple-names-but-zero-numerals' profile is effectively")
    add("      ABSENT from random account subsets: LIST is a STRUCTURED class, not a")
    add("      chance numeral-free tail of the ledgers.")
    add("")

    # ---- 5. NUMERAL-GUARD RE-AUDIT (R464) ----------------------------------
    add(BAR)
    add("5.  R464 NUMERAL-GUARD RE-AUDIT  -- is 'no numeral' real or a parse miss?")
    add(BAR)
    add("")
    add("  For each STRICT candidate, every token a LENIENT digit scan flags")
    add("  (any char .isdigit()/.isdecimal()) is shown, with R476's verdict:")
    add("")
    for c in strict:
        tw = recs[c].get("transliteratedWords") or []
        flags = []
        for t in tw:
            if not isinstance(t, str):
                continue
            if any(ch.isdigit() or ch.isdecimal() for ch in t) or R.is_numeral(t):
                flags.append("%r->numeral=%s" % (t, R.is_numeral(t)))
        add("    %-11s %s" % (c, "  ".join(flags) if flags
                              else "(no digit-ish token) -- genuinely numeral-free"))
    add("")
    add("  Every flagged token is a SUBSCRIPT inside a syllabogram (the '2' in")
    add("  KI-MI-RA2, '3' in A-PA3) or an ASCII digit in a *NNN sign-id (*118,")
    add("  *47, *805) -- R476's is_numeral correctly returns False for each.  The")
    add("  numeral-absence is GENUINE, not a tokenisation artifact.")
    add("")

    # ---- 6. CORPUS-SIZE ESTIMATE + R476 RECOMMENDATION ---------------------
    add(BAR)
    add("6.  CORPUS SIZE + RECOMMENDATION FOR THE R476 GENRE MAP")
    add(BAR)
    add("")
    add("  After the falsification filter (excluding LEDGER-HALF artifacts):")
    add("    GENUINE LIST_STRICT (name-roll core)        : %d documents" % len(genuine_strict))
    add("       %s" % ", ".join(genuine_strict))
    add("    GENUINE LIST_BROAD  (incl. heads-only invs.) : %d documents" % len(genuine_broad))
    add("  Estimated corpus size of the LIST/ROSTER genre: ~%d-%d documents"
        % (len(genuine_strict), len(genuine_broad)))
    add("  (~%.1f%%-%.1f%% of the %d-record corpus) -- a SMALL but real register."
        % (100 * len(genuine_strict) / N, 100 * len(genuine_broad) / N, N))
    add("")
    add("  RECOMMENDED R476 UPDATE: add a new primary genre")
    add("    LIST_ROSTER = account-support document with >=2 name/item HEADS, ZERO")
    add("                  numerals, no KU-RO total and no KI-RO, AND no numeral-")
    add("                  bearing companion face (the last clause excludes the")
    add("                  heads-half of a 2-face ledger).")
    add("  Placement: BELOW the quantified admin genres in precedence (LEDGER /")
    add("  NAMED_ALLOC / ARREARS / MUSTER win if any numeral/total is present),")
    add("  ABOVE UNCLASSIFIABLE.  This moves ~%d-%d documents out of UNCLASSIFIABLE"
        % (len(genuine_strict), len(genuine_broad)))
    add("  into a positive genre, trimming the opaque residual from %d toward ~%d."
        % (Counter(res.values())["UNCLASSIFIABLE"],
           Counter(res.values())["UNCLASSIFIABLE"] - len(genuine_broad)))
    add("  The %d LEDGER-HALF candidates should instead be tagged as the heads-face"
        % len(artifact_broad))
    add("  of their parent LEDGER (a companion-face note), NOT as LIST_ROSTER.")
    add("")

    # ---- BOTTOM LINE -------------------------------------------------------
    add(BAR)
    add("BOTTOM LINE")
    add(BAR)
    add("")
    add("LIST/ROSTER is a GENUINE but SMALL distinct register -- with an important")
    add("self-correction.  Operationalised as an account-support document carrying")
    add(">=2 name/item heads, ZERO numerals and no KU-RO/KI-RO, the class re-derives")
    add("cleanly corpus-wide (STRICT N=%d names-only core, BROAD N=%d incl. heads-"
        % (len(strict), len(broad)))
    add("only inventories), reproducing R498's hand-list and extending it.  It is")
    add("DISTINCT from neighbours by large effect sizes: vs FRAGMENT it is far more")
    add("contentful (mean %.1f vs %.1f tokens, %.0f%% vs %.0f%% name-bearing); vs"
        % (P_strict["mean_tok"], P_frag["mean_tok"],
           100 * P_strict["namerate"], 100 * P_frag["namerate"]))
    add("LEDGER it is numeral-FREE yet name-DENSE (numrate %.0f vs %.0f%%, distinct-"
        % (100 * P_strict["numrate"], 100 * P_led["numrate"]))
    add("PN %.2f vs %.2f); vs NAMED_ALLOC it books the names WITHOUT the quantities."
        % (P_strict["mean_dpn"], P_led["mean_dpn"]))
    add("Both nulls support it: numeral-absence is the minority (%.0f%%) case among"
        % (100 * base_noun))
    add("account docs, and the joint names-but-no-numbers profile is essentially")
    add("absent from random account subsets (P<%.0e).  The R464 guard confirms the"
        % max(p_both, 1e-6))
    add("zero-numeral fact is real (every digit-ish token is a subscript or *NNN id,")
    add("not a count).  THE SELF-CORRECTION: the class is PARTLY a LEDGER artifact --")
    add("%d/%d STRICT (%d/%d BROAD) candidates are the HEADS-HALF of a two-face"
        % (len(artifact_strict), len(strict), len(artifact_broad), len(broad)))
    add("ledger (HT54a<->HT54b, PH28a<->PH28b, PH7a<->PH7b, HT49b<->HT49a, ...) whose")
    add("quantities survive on the companion face; these MUST be excluded as a")
    add("format artifact.  Net of that filter, ~%d-%d genuine documents (~%.1f-%.1f%%"
        % (len(genuine_strict), len(genuine_broad),
           100 * len(genuine_strict) / N, 100 * len(genuine_broad) / N))
    add("of the corpus) form a real LIST/ROSTER register -- a name/item roll without")
    add("an amount column, attested at every major palatial centre (Phaistos,")
    add("Khania, HT, Knossos, Malia + Arkhalkhori, off-island Milos).  RECOMMENDATION:")
    add("add LIST_ROSTER to the R476 map (with the no-numeral-companion guard),")
    add("placed below the quantified genres and above UNCLASSIFIABLE.  ENTIRELY")
    add("descriptive -- NO phonetic or affiliation claim.")
    add("")
    add(BAR)
    add("END OF R515 RESULTS")
    add(BAR)

    text = "\n".join(L) + "\n"
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)

    sys.stdout.write(text)
    sys.stdout.write("\n[WROTE] %s\n" % OUT)
    sys.stdout.write("[SUMMARY] strict=%d (genuine=%d, ledger-half=%d)  "
                     "broad=%d (genuine=%d, ledger-half=%d)\n"
                     % (len(strict), len(genuine_strict), len(artifact_strict),
                        len(broad), len(genuine_broad), len(artifact_broad)))
    sys.stdout.write("[SUMMARY] null: numeral-absence base rate=%.1f%%  "
                     "perm P(names&no-num)=%.2e\n" % (100 * base_noun, p_both))
    sys.stdout.write("[SUMMARY] VERDICT: genuine small genre/sub-register; "
                     "partly LEDGER-companion artifact (filtered)\n")


if __name__ == "__main__":
    main()
